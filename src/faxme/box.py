"""La boîte elle-même : l'écran, les deux boutons, la caméra et le courrier.

Trois fils d'exécution : l'interface, la relève du courrier toutes les minutes,
et un seul travail long à la fois (photo ou envoi). SQLite n'aime pas être
partagé entre fils : chacun ouvre donc son propre ``Store`` sur le même dossier.

Avec ``demo=True``, tout tourne sur un PC : une fenêtre, la souris pour le doigt,
les touches L et E pour les deux boutons, et aucun e-mail réel.
"""

from __future__ import annotations

import queue
import sys
import tempfile
import threading
import time
from collections.abc import Callable
from datetime import datetime, timedelta

from PIL import Image

from . import imaging, service, simulate
from .capture import FileSource, PiCameraSource
from .config import Config
from .contacts import Contact
from .mailbox import Gateway
from .screen import HEIGHT, WIDTH, Screen
from .store import Store

# Au-delà, on prévient : le courrier n'arrive plus et l'enfant ne peut pas le deviner.
SILENCE = timedelta(minutes=30)


class Pin:
    """Une sortie du Pi, ou rien du tout si elle n'est pas câblée."""

    def __init__(self, number: int):
        self._device = None
        if number:
            from gpiozero import DigitalOutputDevice

            self._device = DigitalOutputDevice(number)

    def set(self, on: bool) -> None:
        if self._device is not None:
            self._device.value = on


class Worker:
    """Exécute un travail long à côté, puis rend le résultat au fil de l'interface."""

    def __init__(self) -> None:
        self._done: queue.Queue = queue.Queue()

    def run(self, work: Callable, done: Callable) -> None:
        def job() -> None:
            try:
                self._done.put((done, work(), None))
            except Exception as error:  # noqa: BLE001 - l'interface décide quoi en dire
                print(f"[boîte] {error!r}", file=sys.stderr)
                self._done.put((done, None, error))

        threading.Thread(target=job, daemon=True).start()

    def deliver(self) -> None:
        while not self._done.empty():
            done, result, error = self._done.get()
            done(result, error)


def poll_forever(
    data_dir: str, config: Config, gateway: Gateway, state: dict, stop: threading.Event
) -> None:
    """Relève le courrier en boucle. Une panne de réseau ne doit rien figer."""
    store = Store(data_dir, config)
    while not stop.is_set():
        try:
            report = service.collect(store, config, gateway, for_screen=True)
            state["last_ok"] = datetime.now()
            if report.accepted or report.rejected:
                print(f"[courrier] {report}")
            store.purge()
        except Exception as error:  # noqa: BLE001 - le réseau tombe, la boîte reste vivante
            print(f"[courrier] relève impossible : {error}", file=sys.stderr)
        stop.wait(config.mail.poll_seconds)
    store.close()


def demo_config(config: Config) -> Config:
    from dataclasses import replace

    contacts = config.contacts or tuple(
        Contact(name, "email", f"{name.lower()}@example.com")
        for name in ("Mamie", "Papi", "Papa", "Léo")
    )
    # Jamais endormie : on l'essaie souvent le soir.
    quota = replace(config.quota, night_start_hour=0, night_end_hour=0)
    return replace(config, contacts=contacts, quota=quota)


def fill_demo(store: Store, config: Config) -> None:
    """Deux lettres pour essayer : un texte, et un texte avec photo."""
    names = [c.name for c in config.contacts if c.kind == "email"]
    now = datetime.now()
    store.add(
        direction="in", contact=names[0], source="email", created_at=now - timedelta(hours=3),
        text="Coucou mon Raph !\n\nCe matin, on a vu des dauphins depuis le bateau. Il y en avait "
             "au moins six, et un tout petit qui sautait.\n\nTu me fais un dessin de la mer ?\n\n"
             "Gros bisous de Bretagne",
    )
    store.add(
        direction="in", contact=names[-1], source="email", created_at=now - timedelta(minutes=20),
        text="Regarde ma maison !\nTu viens jouer mercredi ?",
        photos=[_paper_only(simulate.fake_drawing(config), config)],
    )


def _paper_only(photo: Image.Image, config: Config) -> Image.Image:
    width, height = photo.size
    left, top, right, bottom = simulate.crop_for(config, 1.2)
    return photo.crop((int(left * width), int(top * height), int(right * width), int(bottom * height)))


def run(
    config: Config, *, data_dir: str, password: str = "", demo: bool = False,
    photo: str | None = None, fullscreen: bool = True,
) -> int:
    import pygame

    if demo:
        config = demo_config(config)
        data_dir = tempfile.mkdtemp(prefix="faxme-demo-")
    store = Store(data_dir, config)
    pins = config.screen
    lamp, light, backlight = (
        Pin(0 if demo else n) for n in (pins.lamp_pin, pins.light_pin, pins.backlight_pin)
    )
    state = {"last_ok": datetime.now()}
    stop = threading.Event()
    camera = None

    if demo:
        fill_demo(store, config)

        def grab() -> Image.Image:
            time.sleep(0.8)
            if photo:
                return FileSource(photo).grab()
            return _paper_only(simulate.fake_drawing(config), config)

        def send(contact: Contact, picture: Image.Image) -> None:
            time.sleep(1.2)
            local = Store(data_dir, config)
            message = local.add(direction="out", contact=contact.name, source="email", photos=[picture])
            local.settle(message.id, "sent")
            local.close()
    else:
        gateway = Gateway(config, password)
        camera = PiCameraSource(config)

        def grab() -> Image.Image:
            light.set(True)
            try:
                time.sleep(0.6)  # le temps que l'exposition se règle
                return imaging.orient_and_crop(camera.grab(), config)
            finally:
                light.set(False)

        def send(contact: Contact, picture: Image.Image) -> None:
            local = Store(data_dir, config)
            try:
                service.send_letter(local, config, gateway, contact, picture)
            finally:
                local.close()

        threading.Thread(
            target=poll_forever, args=(data_dir, config, gateway, state, stop), daemon=True
        ).start()

    worker = Worker()
    screen = Screen(config, store, grab=grab, send=send, run=worker.run)

    pygame.init()
    window = pygame.display.set_mode(
        (WIDTH, HEIGHT), pygame.FULLSCREEN if fullscreen and not demo else 0
    )
    pygame.display.set_caption("Faxme — L : bouton bleu, E : bouton vert, Échap : quitter")
    if not demo:
        pygame.mouse.set_visible(False)

    # gpiozero appelle depuis son propre fil : on ne fait que poster un événement.
    read_event, write_event = pygame.event.custom_type(), pygame.event.custom_type()
    buttons = []
    if not demo:
        from gpiozero import Button

        for pin, kind in ((pins.read_pin, read_event), (pins.write_pin, write_event)):
            button = Button(pin, bounce_time=0.05)
            button.when_pressed = lambda kind=kind: pygame.event.post(pygame.event.Event(kind))
            buttons.append(button)

    shown = None
    clock = pygame.time.Clock()
    next_lamp = 0.0
    try:
        while True:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return 0
                if event.type == pygame.KEYDOWN and demo:
                    if event.key == pygame.K_ESCAPE:
                        return 0
                    if event.key == pygame.K_l:
                        screen.press_read()
                    if event.key == pygame.K_e:
                        screen.press_write()
                elif event.type == read_event:
                    screen.press_read()
                elif event.type == write_event:
                    screen.press_write()
                elif event.type == pygame.MOUSEBUTTONDOWN:  # le tactile arrive aussi par là
                    screen.touch(*event.pos)
            worker.deliver()
            screen.trouble = (
                "Le courrier n'arrive plus : appelle un adulte"
                if not demo and datetime.now() - state["last_ok"] > SILENCE else ""
            )
            screen.tick()
            if time.monotonic() >= next_lamp:
                next_lamp = time.monotonic() + 1
                lamp.set(screen.lamp)
                if demo:
                    mail = "● courrier" if screen.lamp else "○ rien de neuf"
                    pygame.display.set_caption(f"Faxme  {mail}  —  L : LIRE   E : ÉCRIRE   Échap : quitter")
            frame = screen.image()
            pixels = frame.tobytes()
            if pixels != shown:
                backlight.set(screen.awake)
                window.blit(pygame.image.frombytes(pixels, frame.size, "RGB"), (0, 0))
                pygame.display.flip()
                shown = pixels
            clock.tick(20)
    except KeyboardInterrupt:
        return 0
    finally:
        stop.set()
        lamp.set(False)
        if camera is not None:
            camera.close()
        store.close()
        pygame.quit()
