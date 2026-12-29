"""L'interface de la boîte : ce que l'enfant voit, et ce que font les boutons.

Rien ici ne connaît pygame, la caméra ou les broches : ``Screen`` reçoit des
appuis et des touchers, et dessine une image de 1024 × 600. C'est ``box.py`` qui
l'affiche. L'interface entière se teste donc sans matériel.

Trois règles : pas de clavier, pas de défilement (on tourne des pages), et
l'écran ne s'allume que si l'enfant appuie sur un bouton.
"""

from __future__ import annotations

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageOps

from .config import Config
from .contacts import AddressBook, Contact
from .fonts import load_font
from .store import Store
from .textletter import wrap
from .ticket import french_date

WIDTH, HEIGHT = 1024, 600

# Une page de livre plutôt qu'un écran : papier crème, encre, aucun effet.
PAPER = (243, 239, 228)
CARD = (252, 250, 244)
INK = (43, 42, 40)
SOFT = (122, 116, 104)
LINE = (206, 199, 183)
# Les couleurs des deux boutons physiques, et d'eux seuls.
BLUE = (47, 111, 196)
GREEN = (52, 134, 78)
RED = (176, 58, 46)

FOOTER = 112  # hauteur de la barre de boutons
MARGIN = 48
LINE_HEIGHT = 48


@dataclass
class Tap:
    """Une zone de l'écran qui réagit au doigt."""

    box: tuple[int, int, int, int]
    action: Callable[[], None]


def printable(text: str) -> str:
    """Retire les émojis : la police les afficherait en carrés vides."""
    kept = "".join(
        c for c in text
        if ord(c) < 0x2600 or unicodedata.category(c)[0] in "LNP"
    )
    return kept.replace("\u200d", "").replace("\ufe0f", "")


def enhance(photo: Image.Image) -> Image.Image:
    """Éclaircit la feuille photographiée, sans toucher à ses couleurs."""
    photo = ImageOps.autocontrast(photo.convert("RGB"), cutoff=1, preserve_tone=True)
    photo.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
    return photo


class Screen:
    """Les états de l'écran. ``run`` lance un travail long hors de l'interface."""

    def __init__(
        self,
        config: Config,
        store: Store,
        *,
        grab: Callable[[], Image.Image],
        send: Callable[[Contact, Image.Image], None],
        run: Callable[[Callable[[], object], Callable[[object, Exception | None], None]], None],
        clock: Callable[[], datetime] = datetime.now,
    ):
        self.config = config
        self.store = store
        self.contacts = [c for c in AddressBook(config.contacts) if c.kind == "email"][:5]
        self.trouble = ""  # rempli par box.py quand le courrier n'arrive plus
        self._grab, self._send, self._run, self._clock = grab, send, run, clock
        self._faces: dict[tuple[str, int], Image.Image] = {}
        self._touched_at = clock()
        self._pages: list[tuple[str, int]] = []
        self._position = 0
        self._photo: Image.Image | None = None
        self._chosen: Contact | None = None
        self.sleep()

    # --- ce que box.py regarde -------------------------------------------------

    @property
    def awake(self) -> bool:
        return self.state != "off"

    @property
    def lamp(self) -> bool:
        """Le bouton bleu est allumé : il y a du courrier à lire."""
        return bool(self.store.pending("in")) and not self.store.is_night(self._clock())

    def tick(self) -> None:
        if not self.awake or self.state == "busy":
            return
        idle = (self._clock() - self._touched_at).total_seconds()
        limit = 8 if self.state == "notice" else self.config.screen.idle_seconds
        if idle >= limit:
            self.sleep()

    # --- ce que l'enfant fait --------------------------------------------------

    def press_read(self) -> None:
        """Le bouton bleu : la plus ancienne lettre non lue, sinon la dernière lue."""
        if not self._wake():
            return
        letters = self.store.readable()
        if not letters:
            self._notice("Pas de lettre pour l'instant", "Le bouton bleu s'allumera quand il y en aura une.")
            return
        self._letters = letters
        self._pages = [
            (m.id, page) for m in letters for page in range(len(self._content(m)))
        ]
        unread = {m.id for m in letters if m.state == "pending"}
        first = next((i for i, (mid, _) in enumerate(self._pages) if mid in unread), None)
        if first is None:
            first = self._pages.index((letters[-1].id, 0))
        self.state = "letter"
        self._go_to(first)

    def press_write(self) -> None:
        """Le bouton vert : photographie la feuille."""
        if not self._wake():
            return
        if self.store.credits_left(self._clock()) <= 0:
            self._notice(
                "C'est tout pour aujourd'hui",
                f"Tu as déjà envoyé {self.config.quota.daily_letters} lettres. Garde celle-ci pour demain !",
            )
            return
        self._photo = self._chosen = None
        self._busy("Je photographie ta feuille…", "Ne la bouge pas.")

        def done(photo, error) -> None:
            if error:
                self._notice("La photo n'a pas marché", "Réessaie. Si ça recommence, appelle un adulte.", RED)
                return
            self._photo = photo
            self.state = "preview"
            self._touch()

        self._run(lambda: enhance(self._grab()), done)

    def touch(self, x: int, y: int) -> None:
        if not self.awake or self.state == "busy":
            return
        self._touch()
        for tap in self._taps():
            left, top, right, bottom = tap.box
            if left <= x < right and top <= y < bottom:
                tap.action()
                return

    def sleep(self) -> None:
        self.state = "off"
        self._photo = self._chosen = None
        self._message = ("", "", INK)

    # --- passages d'un état à l'autre --------------------------------------------

    def _touch(self) -> None:
        self._touched_at = self._clock()

    def _wake(self) -> bool:
        if self.state == "busy":
            return False
        self._touch()
        if self.store.is_night(self._clock()):
            self._notice("La boîte dort", f"Elle se réveille à {self.config.quota.night_end_hour} heures. À demain !")
            return False
        return True

    def _notice(self, title: str, detail: str, colour=INK) -> None:
        self.state, self._message = "notice", (title, detail, colour)
        self._touch()

    def _busy(self, title: str, detail: str = "") -> None:
        self.state, self._message = "busy", (title, detail, INK)

    def _go_to(self, position: int) -> None:
        self._position = max(0, min(len(self._pages) - 1, position))
        letter = self._letter()
        if letter.state == "pending" and self.store.db.execute(
            "SELECT state FROM messages WHERE id = ?", (letter.id,)
        ).fetchone()["state"] == "pending":
            self.store.settle(letter.id, "read", self._clock())

    def _letter(self):
        message_id = self._pages[self._position][0]
        return next(m for m in self._letters if m.id == message_id)

    def _choose(self) -> None:
        self.state = "choose"
        if len(self.contacts) == 1:
            self._chosen = self.contacts[0]

    def _select(self, contact: Contact) -> None:
        self._chosen = contact

    def _send_now(self) -> None:
        contact, photo = self._chosen, self._photo
        self._busy(f"Ta lettre part vers {contact.name}…")

        def done(_, error) -> None:
            if error:
                self.state = "failed"
                self._touch()
                return
            self._photo = None
            left = self.store.credits_left(self._clock())
            more = "C'était la dernière d'aujourd'hui." if not left else (
                "Encore 1 lettre possible aujourd'hui." if left == 1
                else f"Encore {left} lettres possibles aujourd'hui."
            )
            self._notice(f"C'est parti vers {contact.name} !", more, GREEN)

        self._run(lambda: self._send(contact, photo), done)

    # --- dessin ----------------------------------------------------------------

    def _taps(self) -> list[Tap]:
        """Les zones actives. L'écran et les touchers lisent la même liste."""
        return [Tap(box, action) for box, _, _, action in self._buttons()] + (
            [Tap(box, lambda c=c: self._select(c)) for c, box in self._face_boxes()]
            if self.state == "choose" else []
        )

    def _buttons(self) -> list[tuple]:
        """(zone, texte, couleur ou None, action) pour la barre du bas."""
        top, bottom = HEIGHT - FOOTER + 14, HEIGHT - 18
        left = (MARGIN, top, MARGIN + 300, bottom)
        right = (WIDTH - MARGIN - 380, top, WIDTH - MARGIN, bottom)
        if self.state == "letter":
            found = []
            if self._position > 0:
                found.append(((MARGIN, top, MARGIN + 220, bottom), "◀  Avant", None,
                              lambda: self._go_to(self._position - 1)))
            if self._position < len(self._pages) - 1:
                same = self._pages[self._position + 1][0] == self._pages[self._position][0]
                label = "La suite  ▶" if same else "Lettre suivante  ▶"
                found.append((right, label, BLUE, lambda: self._go_to(self._position + 1)))
            return found
        if self.state == "preview":
            return [(left, "Reprendre", None, self.press_write),
                    (right, "Choisir à qui  ▶", GREEN, self._choose)]
        if self.state == "choose":
            back = (left, "◀  Revoir", None, lambda: setattr(self, "state", "preview"))
            if self._chosen is None:
                return [back]
            return [back, (right, f"Envoyer à {self._chosen.name}", GREEN, self._send_now)]
        if self.state == "failed":
            return [(left, "Abandonner", None, self.sleep),
                    (right, "Réessayer", GREEN, self._send_now)]
        if self.state == "notice":
            return [((WIDTH // 2 - 150, top, WIDTH // 2 + 150, bottom), "D'accord", None, self.sleep)]
        return []

    def image(self) -> Image.Image:
        if not self.awake:
            return Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        image = Image.new("RGB", (WIDTH, HEIGHT), PAPER)
        draw = ImageDraw.Draw(image)
        if self.state == "letter":
            self._draw_letter(image, draw)
        elif self.state == "preview":
            self._title(draw, "Ta lettre est bien visible ?")
            self._framed(image, draw, self._photo, (MARGIN, 96, WIDTH - MARGIN, HEIGHT - FOOTER))
        elif self.state == "choose":
            self._title(draw, "À qui veux-tu l'envoyer ?")
            for contact, box in self._face_boxes():
                self._draw_face(image, draw, contact, box)
        elif self.state == "failed":
            self._centred(draw, "Ta lettre n'est pas partie",
                          "Rien n'est perdu. Réessaie, ou appelle un adulte.", RED)
        else:
            self._centred(draw, *self._message)
        for box, label, colour, _ in self._buttons():
            draw.rounded_rectangle(box, 18, fill=colour or CARD, outline=colour or LINE, width=2)
            self._fit(draw, label, box, 30, "white" if colour else INK)
        if self.trouble and self.state in ("notice", "letter"):
            draw.rectangle((0, 0, WIDTH, 40), fill=RED)
            draw.text((WIDTH // 2, 20), self.trouble, font=load_font(20, bold=True), fill="white", anchor="mm")
        return image

    @staticmethod
    def _title(draw, text: str) -> None:
        draw.text((MARGIN, 50), text, font=load_font(38, bold=True, serif=True), fill=INK, anchor="lm")

    @staticmethod
    def _centred(draw, title: str, detail: str, colour) -> None:
        big, small = load_font(50, bold=True, serif=True), load_font(28, serif=True)
        lines = wrap([title], big, WIDTH - 2 * MARGIN, draw)
        below = wrap([detail], small, WIDTH - 4 * MARGIN, draw) if detail else []
        y = (HEIGHT - FOOTER) // 2 - (len(lines) * 62 + len(below) * 40) // 2 + 31
        for line in lines:
            draw.text((WIDTH // 2, y), line, font=big, fill=colour, anchor="mm")
            y += 62
        for line in below:
            draw.text((WIDTH // 2, y + 6), line, font=small, fill=SOFT, anchor="mm")
            y += 40

    @staticmethod
    def _fit(draw, text: str, box, size: int, fill) -> None:
        font = load_font(size, bold=True)
        while draw.textlength(text, font=font) > box[2] - box[0] - 28 and size > 14:
            size -= 1
            font = load_font(size, bold=True)
        draw.text(((box[0] + box[2]) // 2, (box[1] + box[3]) // 2), text, font=font, fill=fill, anchor="mm")

    @staticmethod
    def _framed(image, draw, photo: Image.Image, area) -> None:
        shown = photo.copy()
        shown.thumbnail((area[2] - area[0] - 8, area[3] - area[1] - 8), Image.Resampling.LANCZOS)
        x = (area[0] + area[2] - shown.width) // 2
        y = (area[1] + area[3] - shown.height) // 2
        draw.rectangle((x - 4, y - 4, x + shown.width + 3, y + shown.height + 3), fill="white", outline=LINE, width=2)
        image.paste(shown, (x, y))

    # --- lettres ---------------------------------------------------------------

    def _content(self, message) -> list:
        """Les pages d'une lettre : des groupes de lignes, puis les photos."""
        pages: list = []
        text = printable(message.text)
        if text:
            font = load_font(34, serif=True)
            probe = ImageDraw.Draw(Image.new("L", (1, 1)))
            lines = wrap(text.split("\n"), font, WIDTH - 2 * MARGIN - 40, probe)
            page: list[tuple[int, str]] = []  # (hauteur dans la page, ligne)
            y, room = 0, HEIGHT - FOOTER - 122
            for line in lines:
                step = LINE_HEIGHT if line else LINE_HEIGHT // 2  # un blanc prend moins de place
                if line and y + LINE_HEIGHT > room:
                    pages.append(page)
                    page, y = [], 0
                if line:
                    page.append((y, line))
                y += step if line or page else 0
            pages.append(page)
        return pages + message.photos()

    def _draw_letter(self, image, draw) -> None:
        letter = self._letter()
        content = self._content(letter)
        number = self._pages[self._position][1]
        contact = next((c for c in self.contacts if c.name == letter.contact), None)
        x = MARGIN
        if contact is not None:
            image.paste(self._face(contact, 64), (x, 22), self._disc(64))
            x += 80
        top = 54 if not self.trouble else 64
        draw.text((x, top), letter.contact, font=load_font(36, bold=True, serif=True), fill=INK, anchor="lm")
        date = french_date(letter.created_at)
        draw.text((WIDTH - MARGIN, top), date, font=load_font(22, serif=True), fill=SOFT, anchor="rm")
        draw.line((MARGIN, 98, WIDTH - MARGIN, 98), fill=LINE, width=2)
        page = content[number]
        if isinstance(page, Image.Image):
            self._framed(image, draw, page, (MARGIN, 108, WIDTH - MARGIN, HEIGHT - FOOTER))
        else:
            font = load_font(34, serif=True)
            for y, line in page:
                draw.text((MARGIN + 20, 114 + y), line, font=font, fill=INK)
        if len(content) > 1:
            draw.text((WIDTH // 2 - 60, HEIGHT - FOOTER // 2), f"{number + 1} / {len(content)}",
                      font=load_font(24, serif=True), fill=SOFT, anchor="mm")

    # --- visages ---------------------------------------------------------------

    def _face_boxes(self) -> list[tuple[Contact, tuple[int, int, int, int]]]:
        count = max(1, len(self.contacts))
        cell = min(230, (WIDTH - 2 * MARGIN) // count)
        start = (WIDTH - cell * count) // 2
        return [
            (contact, (start + i * cell, 130, start + (i + 1) * cell, HEIGHT - FOOTER - 10))
            for i, contact in enumerate(self.contacts)
        ]

    def _draw_face(self, image, draw, contact: Contact, box) -> None:
        size = min(170, box[2] - box[0] - 24)
        x, y = (box[0] + box[2] - size) // 2, box[1] + 30
        if contact == self._chosen:
            draw.ellipse((x - 10, y - 10, x + size + 9, y + size + 9), fill=GREEN)
            draw.ellipse((x - 3, y - 3, x + size + 2, y + size + 2), fill=PAPER)
        image.paste(self._face(contact, size), (x, y), self._disc(size))
        label = (box[0], y + size + 14, box[2], y + size + 74)
        self._fit(draw, contact.name, label, 32, GREEN if contact == self._chosen else INK)

    @staticmethod
    def _disc(size: int) -> Image.Image:
        mask = Image.new("L", (size * 4, size * 4), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
        return mask.resize((size, size), Image.Resampling.LANCZOS)

    def _face(self, contact: Contact, size: int) -> Image.Image:
        """Le portrait du contact, ou son initiale s'il n'en a pas."""
        key = (contact.name, size)
        if key not in self._faces:
            if contact.photo and Path(contact.photo).exists():
                portrait = ImageOps.exif_transpose(Image.open(contact.photo)).convert("RGB")
                face = ImageOps.fit(portrait, (size, size), Image.Resampling.LANCZOS)
            else:
                face = Image.new("RGB", (size, size), (221, 213, 194))
                ImageDraw.Draw(face).text(
                    (size // 2, size // 2), contact.name[:1].upper(),
                    font=load_font(size // 2, bold=True, serif=True), fill=INK, anchor="mm",
                )
            self._faces[key] = face
        return self._faces[key]
