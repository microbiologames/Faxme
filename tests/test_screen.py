"""L'interface, du bouton jusqu'à l'envoi, sans écran ni caméra."""

from dataclasses import replace
from datetime import datetime, timedelta
from io import BytesIO

import pytest
from PIL import Image

from faxme import mailbox, service
from faxme.config import Config
from faxme.contacts import Contact
from faxme.screen import HEIGHT, WIDTH, Screen, printable
from faxme.store import Store
from faxme.textletter import clean
from tests.test_mailbox import make_book, make_config, make_message
from tests.test_store_service import FakeGateway

NOON = datetime(2026, 12, 29, 12, 0)


class Box:
    """Un écran branché sur de fausses mains, une fausse caméra et une fausse horloge."""

    def __init__(self, tmp_path, contacts=("Mamie", "Papa"), **quota):
        config = make_config()
        self.config = replace(
            config, quota=replace(config.quota, **quota),
            contacts=tuple(Contact(n, "email", f"{n.lower()}@example.com") for n in contacts),
        )
        self.store = Store(tmp_path / "var", self.config)
        self.now = NOON
        self.sent, self.jobs = [], []
        self.camera_ok = self.network_ok = True
        self.screen = Screen(
            self.config, self.store, grab=self.grab, send=self.send,
            run=lambda work, done: self.jobs.append((work, done)), clock=lambda: self.now,
        )

    def grab(self):
        if not self.camera_ok:
            raise OSError("caméra")
        return Image.new("RGB", (800, 600), "white")

    def send(self, contact, photo):
        if not self.network_ok:
            raise OSError("réseau")
        self.sent.append((contact.name, photo))

    def finish(self):
        work, done = self.jobs.pop(0)
        try:
            done(work(), None)
        except OSError as error:
            done(None, error)

    def receive(self, text="Coucou", minutes=0, **more):
        return self.store.add(direction="in", contact="Mamie", source="email", text=text,
                              created_at=NOON + timedelta(minutes=minutes), **more)

    def tap(self, label):
        """Touche le bouton qui porte ce texte, au milieu, comme un doigt."""
        left, top, right, bottom = next(b[0] for b in self.screen._buttons() if label in b[1])
        self.screen.touch((left + right) // 2, (top + bottom) // 2)

    def tap_face(self, name):
        left, top, right, bottom = next(b for c, b in self.screen._face_boxes() if c.name == name)
        self.screen.touch((left + right) // 2, (top + bottom) // 2)


@pytest.fixture
def box(tmp_path):
    return Box(tmp_path)


def test_the_lamp_announces_mail_and_the_screen_stays_dark(box):
    assert not box.screen.lamp
    box.receive()
    assert box.screen.lamp and not box.screen.awake
    assert box.screen.image().getbbox() is None  # tout noir


def test_reading_turns_the_lamp_off_only_when_everything_is_read(box):
    box.receive("Première")
    box.receive("Deuxième", minutes=5)
    box.screen.press_read()
    assert box.screen._letter().text == "Première"
    assert box.screen.lamp
    box.tap("Lettre suivante")
    assert box.screen._letter().text == "Deuxième"
    assert not box.screen.lamp


def test_a_read_letter_can_be_read_again(box):
    box.receive("À relire")
    box.screen.press_read()
    box.screen.sleep()
    box.screen.press_read()
    assert box.screen._letter().text == "À relire"


def test_a_long_letter_is_split_into_pages_without_losing_a_word(box):
    words = " ".join(f"mot{i}" for i in range(300))
    box.receive(words)
    box.screen.press_read()
    seen = []
    while True:
        page = box.screen._content(box.screen._letter())[box.screen._pages[box.screen._position][1]]
        seen += [w for _, line in page for w in line.split()]
        assert all(y + 48 <= HEIGHT - 112 - 114 for y, _ in page)  # rien sous les boutons
        if box.screen._position == len(box.screen._pages) - 1:
            break
        box.tap("La suite")
    assert " ".join(seen) == words


def test_writing_goes_from_the_green_button_to_the_chosen_person(box):
    box.screen.press_write()
    box.finish()
    box.tap("Choisir")
    box.tap_face("Papa")
    assert box.sent == []  # toucher un visage ne suffit pas : il faut confirmer
    box.tap("Envoyer à Papa")
    box.finish()
    assert [name for name, _ in box.sent] == ["Papa"]


def test_nothing_can_be_sent_before_choosing_someone(box):
    box.screen.press_write()
    box.finish()
    box.tap("Choisir")
    assert not any("Envoyer" in b[1] for b in box.screen._buttons())


def test_a_failed_send_keeps_the_letter_for_another_try(box):
    box.screen.press_write()
    box.finish()
    box.tap("Choisir")
    box.tap_face("Mamie")
    box.network_ok = False
    box.tap("Envoyer")
    box.finish()
    assert box.screen.state == "failed"
    box.network_ok = True
    box.tap("Réessayer")
    box.finish()
    assert len(box.sent) == 1


def test_a_broken_camera_says_so(box):
    box.camera_ok = False
    box.screen.press_write()
    box.finish()
    assert box.screen.state == "notice" and "photo" in box.screen._message[0]


def test_the_buttons_do_nothing_while_a_letter_is_leaving(box):
    box.screen.press_write()
    box.screen.press_write()
    box.screen.press_read()
    assert len(box.jobs) == 1 and box.screen.state == "busy"


def test_the_screen_goes_dark_when_left_alone(box):
    box.receive()
    box.screen.press_read()
    box.now += timedelta(seconds=box.config.screen.idle_seconds - 1)
    box.screen.tick()
    assert box.screen.awake
    box.now += timedelta(seconds=2)
    box.screen.tick()
    assert not box.screen.awake


def test_the_box_sleeps_at_night(box):
    box.receive()
    box.now = NOON.replace(hour=22)
    assert not box.screen.lamp
    box.screen.press_read()
    assert box.screen.state == "notice"
    assert box.store.pending()  # la lettre reste non lue pour demain


def test_the_quota_is_explained_before_the_photo(tmp_path):
    box = Box(tmp_path, daily_letters=0)
    box.screen.press_write()
    assert box.screen.state == "notice" and box.jobs == []


def test_every_state_fits_the_screen_with_five_long_names(tmp_path):
    names = ("Grand-mère Marie-Françoise", "Papi", "Papa", "Tonton Jean-Baptiste", "Léo")
    box = Box(tmp_path, contacts=names)
    box.screen.press_write()
    box.finish()
    box.tap("Choisir")
    box.tap_face(names[0])
    assert box.screen.image().size == (WIDTH, HEIGHT)
    for _, (left, _, right, _) in box.screen._face_boxes():
        assert 0 <= left < right <= WIDTH


def test_emojis_do_not_become_empty_squares():
    assert printable("Bisous ❤️🐬 à toi ! 5 €") == "Bisous  à toi ! 5 €"


# --- ce qui arrive par e-mail ---------------------------------------------------


@pytest.mark.parametrize("body", [
    "Super dessin !\n\nLe mar. 29 déc. 2026 à 18:02, Raph <raph@example.com> a écrit :\n> Ma maison",
    "Super dessin !\n\nLe mar. 29 déc. 2026 à 18:02, Raph\n<raph@example.com> a écrit :\n\nMa maison",
    "Super dessin !\n\nEnvoyé de mon iPhone",
    "Super dessin !\n-- \nMamie, 02 98 00 00 00",
])
def test_only_the_new_words_of_a_reply_are_kept(body):
    assert clean(body) == ["Super dessin !"]


def test_a_sentence_starting_with_le_is_not_mistaken_for_a_quote():
    text = "Le chat dort.\nLe chien aussi."
    assert clean(text) == text.split("\n")


def test_text_and_photo_are_both_shown_in_colour(tmp_path):
    config = replace(make_config(), contacts=tuple(make_book()))
    store = Store(tmp_path / "var", config)
    buffer = BytesIO()
    Image.new("RGB", (400, 300), (200, 30, 30)).save(buffer, format="JPEG")
    message = make_message(body="Regarde !")
    message.add_attachment(buffer.getvalue(), maintype="image", subtype="jpeg", filename="a.jpg")
    service.collect(store, config, FakeGateway([message]), for_screen=True)
    letter = store.pending()[0]
    red, green, _ = letter.photos()[0].getpixel((200, 150))
    assert letter.text == "Regarde !" and red > 150 > green


def test_an_unreadable_photo_is_mentioned_not_hidden():
    message = make_message(body="Regarde !")
    message.add_attachment(b"pas une image", maintype="image", subtype="jpeg", filename="a.jpg")
    accepted = mailbox.accept(message, make_book(), make_config(), for_screen=True)
    assert "photo" in accepted.text and accepted.photos == []


def test_an_html_only_mail_is_readable():
    message = make_message()
    message.set_content("<style>p{color:red}</style><p>Coucou&nbsp;Raph</p><p>Bisous</p>", subtype="html")
    text = mailbox.accept(message, make_book(), make_config(), for_screen=True).text
    assert [line for line in text.split("\n") if line] == ["Coucou Raph", "Bisous"]


# --- ce qu'on garde ---------------------------------------------------------------


def test_only_the_last_read_letters_are_kept(tmp_path):
    config = make_config()
    config = replace(config, screen=replace(config.screen, keep_letters=2))
    store = Store(tmp_path / "var", config)
    for i in range(5):
        m = store.add(direction="in", contact="Mamie", source="email", text=f"n{i}",
                      created_at=NOON + timedelta(minutes=i))
        if i < 4:
            store.settle(m.id, "read", NOON)
    store.purge(NOON)
    assert [m.text for m in store.readable()] == ["n2", "n3", "n4"]  # n4 n'est pas lue


def test_a_failed_send_costs_no_credit(tmp_path):
    config = replace(make_config(), contacts=tuple(make_book()))
    store = Store(tmp_path / "var", config)
    gateway = FakeGateway()
    gateway.fail_send = True
    with pytest.raises(OSError):
        service.send_letter(store, config, gateway, make_book().by_name("Mamie"),
                            Image.new("RGB", (50, 50)), now=NOON)
    assert store.credits_left(NOON) == config.quota.daily_letters
    gateway.fail_send = False
    service.send_letter(store, config, gateway, make_book().by_name("Mamie"),
                        Image.new("RGB", (50, 50)), now=NOON)
    parts = [p.get_content_type() for p in gateway.sent[0].walk() if p.get_filename()]
    assert parts == ["image/jpeg"]


def test_the_example_file_configures_the_screen():
    config = Config.load("exemple-boite.toml")
    assert config.screen.idle_seconds == 120
