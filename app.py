"""QR Message: type a message, add photos, share them as a QR code.

The QR code holds a link to this same app. Opening the link shows the message.
"""

import html
import io
from urllib.parse import urlparse

import qrcode
import streamlit as st
from PIL import Image, ImageOps

import storage

MAX_PHOTOS = 10
MAX_MESSAGE_LENGTH = 20000
MAX_PHOTO_SIDE = 1600  # pixels

st.set_page_config(page_title="QR Message", page_icon="💌")


def prepare_photo(file) -> bytes:
    """Shrink a photo and re-encode it, which also drops GPS/camera metadata."""
    image = ImageOps.exif_transpose(Image.open(file)).convert("RGBA")
    image.thumbnail((MAX_PHOTO_SIDE, MAX_PHOTO_SIDE))
    flat = Image.new("RGB", image.size, "white")
    flat.paste(image, mask=image.getchannel("A"))
    out = io.BytesIO()
    flat.save(out, "JPEG", quality=85)
    return out.getvalue()


def make_qr(link: str) -> bytes:
    out = io.BytesIO()
    qrcode.make(link, box_size=12, border=4).save(out, "PNG")
    return out.getvalue()


def app_url() -> str:
    """Address of this app, as it should appear inside the QR code."""
    url = storage.get_secret("PUBLIC_URL") or st.context.url or "http://localhost:8501"
    # Streamlit Community Cloud serves the app from an inner "/~/+/" path.
    return url.split("?")[0].split("/~/")[0].rstrip("/")


def show_message(message_id: str) -> None:
    try:
        content = storage.load(message_id)
    except Exception:
        st.error("The message could not be loaded right now. Please try again.")
        return
    if content is None:
        st.error("This message was not found. It may have been removed.")
        return

    st.title("💌 You have a message")
    if content["message"]:
        with st.container(border=True):
            # Escaped, so the text appears exactly as it was typed.
            st.html(
                '<div style="white-space:pre-wrap;overflow-wrap:anywhere;'
                f'font-size:1.25rem">{html.escape(content["message"])}</div>'
            )
    for photo in content["photos"]:
        st.image(photo, width="stretch")
    st.link_button("Create your own QR message", app_url())


def show_create_page() -> None:
    st.title("💌 QR Message")
    st.write("Type a message, add photos if you like, and share it as a QR code.")

    with st.form("create"):
        message = st.text_area(
            "Your message", height=180, max_chars=MAX_MESSAGE_LENGTH
        )
        files = st.file_uploader(
            f"Photos (optional, up to {MAX_PHOTOS})",
            type=["jpg", "jpeg", "png", "webp"],
            accept_multiple_files=True,
        )
        submitted = st.form_submit_button("Generate QR", type="primary")

    if submitted:
        st.session_state.pop("link", None)
        if not message.strip() and not files:
            st.warning("Type a message or add a photo first.")
        elif len(files) > MAX_PHOTOS:
            st.warning(f"Please add at most {MAX_PHOTOS} photos.")
        else:
            create_link(message, files)

    if "link" in st.session_state:
        show_qr(st.session_state["link"])


def create_link(message: str, files: list) -> None:
    with st.spinner("Creating your QR code..."):
        try:
            photos = [prepare_photo(file) for file in files]
        except Exception:
            st.error("One of the photos could not be read. Please try another file.")
            return
        try:
            message_id = storage.save(message, photos)
        except Exception:
            st.error("The message could not be saved. Please try again.")
            return
    st.session_state["link"] = f"{app_url()}/?id={message_id}"


def show_qr(link: str) -> None:
    qr = make_qr(link)
    st.success("Your QR code is ready. Anyone who scans it can see your message.")
    st.image(qr, width=320)
    st.download_button("Download QR", qr, "qr-message.png", "image/png")
    st.caption("Or share the link:")
    st.code(link, language=None)
    if urlparse(link).hostname in ("localhost", "127.0.0.1"):
        st.warning(
            "This QR code only works on this computer. "
            "Deploy the app to make codes that work on other phones."
        )


if "id" in st.query_params:
    show_message(st.query_params["id"])
else:
    show_create_page()
