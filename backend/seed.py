"""Seed Echos with 100 randomuser.me profiles, Picsum/GIF media, and randomized lorem texts."""
# TRUNCATE TABLE accounts, notifications, conversations, friendships, posts, uploaded_files RESTART IDENTITY CASCADE;
from __future__ import annotations

import io
import json
import random
import urllib.error
import urllib.request
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from pathlib import Path

from PIL import Image, ImageOps
from sqlmodel import Session, select

from ft_transcendence.app.common.utils import time_now
from ft_transcendence.app.core.bootstrap import USER_ROLE_NAME, bootstrap_authorization
from ft_transcendence.app.core.database import get_session
from ft_transcendence.app.core.security import hash_password
from ft_transcendence.app.features import registry  # noqa: F401
from ft_transcendence.app.features.accounts.model import Account
from ft_transcendence.app.features.authorization.model import Role
from ft_transcendence.app.features.bookmarks.model import Bookmark
from ft_transcendence.app.features.friends.model import Friendship
from ft_transcendence.app.features.friends.schema import FriendshipStatus
from ft_transcendence.app.features.likes.model import PostLike
from ft_transcendence.app.features.messages.model import Conversation, Message
from ft_transcendence.app.features.notifications.model import Notification
from ft_transcendence.app.features.posts.model import Post
from ft_transcendence.app.features.profiles.model import Profile
from ft_transcendence.app.features.uploads.model import UploadedFile
from ft_transcendence.app.features.uploads.service import AVATAR_DIR, POST_IMAGE_DIR

DEMO_PASSWORD = "EchosDemo2026!"
BEYONDER_EMAIL = "beyonder@beyonder.com"
BEYONDER_PASSWORD = "beyonder@beyonder.com"
BEYONDER_SPEC = {
    "email": BEYONDER_EMAIL,
    "display_name": "Beyonder",
    "bio": "I am from Beyond. Slay your enemies and all you desire shall be yours.",
    "avatar_url": "https://static0.moviewebimages.com/wordpress/wp-content/uploads/2022/08/beyonder-secret-wars-marvel-villain.jpg?&fit=crop&w=1200&h=675",
}
# (content, as_gif, curated_media_urls)
BEYONDER_POSTS: list[tuple[str, bool, tuple[str, ...] | None]] = [
    (
        "I am from Beyond. Slay your enemies and all you desire shall be yours.",
        True,
        (
            "https://media.tenor.com/UMr2aYv-rIMAAAAM/portal.gif",
            "https://commons.wikimedia.org/wiki/Special:FilePath/Hit_Lightning_Animation.gif",
        ),
    ),
    (
        "Built Battleworld out of spare realities before breakfast. Thoughts on the architecture?",
        False,
        (
            "https://commons.wikimedia.org/wiki/Special:FilePath/Pillars_of_Creation_(NIRCam_Image).jpg?width=900",
            "https://commons.wikimedia.org/wiki/Special:FilePath/Carina_Nebula.jpg?width=900",
        ),
    ),
    (
        "Multiverse patch notes: gravity is optional for the next 48 hours.",
        True,
        (
            "https://media1.tenor.com/m/FqvOyZAUqpwAAAAd/black-hole-gif-black-holes.gif",
            "https://commons.wikimedia.org/wiki/Special:FilePath/Lissajou_rotating.gif",
        ),
    ),
    ("Watching heroes and villains argue in my timeline is peak entertainment.", False, None),
    (
        "Just summoned a cosmic storm over the feed. Let's see who trends today.",
        True,
        (
            "https://commons.wikimedia.org/wiki/Special:FilePath/Hit_Lightning_Animation.gif",
            "https://commons.wikimedia.org/wiki/Special:FilePath/Lightning_animation.gif",
        ),
    ),
    ("Curiosity brought me to this universe. Staying for the chaos and good memes.", False, None),
    (
        "Reminder: omnipotence still doesn't help when your Wi-Fi drops in the Beyond-Realm.",
        False,
        (
            "https://commons.wikimedia.org/wiki/Special:FilePath/Andromeda_galaxy.jpg?width=900",
            "https://commons.wikimedia.org/wiki/Special:FilePath/Messier_81_HST.jpg?width=900",
        ),
    ),
    (
        "Assembled a new planet for the weekend. Drop your favorite coordinates below.",
        True,
        (
            "https://commons.wikimedia.org/wiki/Special:FilePath/Rotating_earth_(large).gif",
            "https://media.tenor.com/n3nCziSRGU4AAAAM/the-kinderverse-kinderverse.gif",
        ),
    ),
    ("Everyone in this network is my friend now. No need to check the requests tab.", False, None),
    (
        "Secret Wars II starts whenever I finish my coffee.",
        False,
        (
            "https://commons.wikimedia.org/wiki/Special:FilePath/Black_hole_-_Messier_87.jpg?width=900",
            "https://commons.wikimedia.org/wiki/Special:FilePath/Carina_Nebula.jpg?width=900",
        ),
    ),
]
USER_AGENT = "EchosSeed/1.0 (https://github.com/ft_transcendence; dev@example.com)"
MAX_IMAGE_BYTES = 10 * 1024 * 1024
USER_COUNT = 100
POST_COUNT = 150
DOWNLOAD_WORKERS = 12

GIF_URLS = [
    "https://commons.wikimedia.org/wiki/Special:FilePath/Hit_Lightning_Animation.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Animated_Fireworks.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Wikipedia20_animated_Lightning.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Lightning_animation.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Rotating_earth_(large).gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Lissajou_rotating.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Walking_cat.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Sleeping-cat.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Mr._Fresh_cat.gif",
    "https://media.tenor.com/esFbaGWK8TgAAAAM/ronaldo-and-messi.gif",
    "https://media.tenor.com/Mh4AT4T-ETAAAAAM/leo-messi-deniro-lionel-messi-robert-deniro.gif",
    "https://media.giphy.com/media/0ozUSezwkH8NaJjJwy/giphy.gif",
    "https://media.giphy.com/media/5vkW427c3Ebf2/giphy.gif",
    "https://media2.giphy.com/media/v1.Y2lkPTc5MGI3NjExYTd5ZnJjYWVpY3MxeDRqbDVxcTM5aG5qeDRnNTQ4azhyYTRzZXphOCZlcD12MV9pbnRlcm5hbF9naWZfYnlfaWQmY3Q9Zw/9uIRSOBMEkOXeYxmj8/giphy.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Dunk.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/12-6_Curveball.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Olympics.gif",
    "https://commons.wikimedia.org/wiki/Special:FilePath/Wax_fire.gif",
    "https://cataas.com/cat/gif?t=1",
    "https://cataas.com/cat/gif?t=2",
    "https://cataas.com/cat/gif?t=3",
    "https://cataas.com/cat/gif?t=4",
]

LOREM_WORDS = (
    "lorem", "ipsum", "dolor", "sit", "amet", "consectetur", "adipiscing", "elit",
    "sed", "do", "eiusmod", "tempor", "incididunt", "ut", "labore", "et", "dolore",
    "magna", "aliqua", "enim", "minim", "veniam", "quis", "nostrud", "exercitation",
    "ullamco", "laboris", "nisi", "aliquip", "ex", "ea", "commodo", "consequat",
    "duis", "aute", "irure", "in", "reprehenderit", "voluptate", "velit", "esse",
    "cillum", "eu", "fugiat", "nulla", "pariatur", "excepteur", "sint", "occaecat",
    "cupidatat", "non", "proident", "sunt", "culpa", "qui", "officia", "deserunt",
    "mollit", "anim", "id", "est", "laborum", "vitae", "elementum", "curabitur",
    "tristique", "senectus", "netus", "malesuada", "fames", "turpis", "egestas",
    "volutpat", "maecenas", "accumsan", "lacus", "vel", "facilisis", "phasellus",
    "vestibulum", "rhoncus", "mattis", "imperdiet", "proin", "fermentum", "leo",
    "urna", "porttitor", "massa", "tincidunt", "ornare", "suspendisse", "potenti",
    "pulvinar", "sapien", "ligula", "ullamcorper", "eget", "nullam", "vehicula",
    "tellus", "integer", "feugiat", "scelerisque", "varius", "morbi", "arcu",
)


def _new_hex() -> str:
    uuid7_fn = getattr(uuid, "uuid7", None)
    return uuid7_fn().hex if callable(uuid7_fn) else uuid.uuid4().hex


def _clip(text: str, limit: int) -> str:
    clean = " ".join(text.split()).strip()
    if len(clean) <= limit:
        return clean
    cut = clean[: limit - 3].rsplit(" ", 1)[0]
    return (cut or clean[: limit - 3]) + "..."


def _lorem_text(rng: random.Random, *, min_sentences: int, max_sentences: int, max_chars: int) -> str:
    sentences: list[str] = []
    for _ in range(rng.randint(min_sentences, max_sentences)):
        words = rng.choices(LOREM_WORDS, k=rng.randint(5, 14))
        words[0] = words[0].capitalize()
        if len(words) > 7 and rng.random() < 0.45:
            comma_at = rng.randint(3, len(words) - 3)
            words[comma_at] = f"{words[comma_at]},"
        punct = "?" if rng.random() < 0.15 else "."
        sentences.append(" ".join(words) + punct)
    return _clip(" ".join(sentences), max_chars)


def _download(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            if resp.status >= 400:
                return None
            data = resp.read(MAX_IMAGE_BYTES + 1)
            return None if len(data) > MAX_IMAGE_BYTES else data
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return None


def _fetch_users(count: int, rng: random.Random) -> list[dict[str, str]]:
    raw = _download(f"https://randomuser.me/api/?results={count + 60}")
    data = None
    if raw:
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            data = None

    users: list[dict[str, str]] = []
    seen_emails: set[str] = set()
    for item in (data or {}).get("results") or []:
        if len(users) >= count:
            break
        name = item.get("name") or {}
        loc = item.get("location") or {}
        raw_email = (item.get("email") or "").strip().lower()
        local = raw_email.split("@", 1)[0]
        second_name = (local.split(".", 1)[1] if "." in local else local).strip(".-")
        if not second_name or ".." in second_name:
            continue
        email = f"{second_name}@example.com"
        if email in seen_emails:
            continue
        seen_emails.add(email)
        display_name = _clip(f"{name.get('first', 'User')} {name.get('last', '')}", 50)
        city = loc.get("city") or "Earth"
        country = loc.get("country") or ""
        loc_line = f"{city}, {country}".strip(", ")
        bio = _clip(f"{loc_line} — {_lorem_text(rng, min_sentences=1, max_sentences=1, max_chars=90)}", 150)
        avatar_url = (item.get("picture") or {}).get("large") or f"https://i.pravatar.cc/256?u={email}"
        users.append({"email": email, "display_name": display_name, "bio": bio, "avatar_url": avatar_url})

    while len(users) < count:
        idx = len(users) + 1
        email = f"user{idx}@example.com"
        if email in seen_emails:
            idx += 1000
            email = f"user{idx}@example.com"
        seen_emails.add(email)
        users.append(
            {
                "email": email,
                "display_name": f"Demo User {idx}",
                "bio": _lorem_text(rng, min_sentences=1, max_sentences=2, max_chars=150),
                "avatar_url": f"https://i.pravatar.cc/256?u={email}",
            }
        )
    rng.shuffle(users)
    return users


def _beyonder_avatar_candidates():
    yield BEYONDER_SPEC["avatar_url"]

    # 2. Marvel Database Fandom API (Earth-616 Beyonder portrait)
    raw = _download(
        "https://marvel.fandom.com/api.php?action=query&titles=Beyonder_(Earth-616)&prop=pageimages&pithumbsize=512&format=json"
    )
    if raw:
        try:
            pages = (json.loads(raw.decode("utf-8")).get("query") or {}).get("pages") or {}
            for page in pages.values():
                src = (page.get("thumbnail") or {}).get("source")
                if isinstance(src, str) and src.startswith("http"):
                    yield src
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass

    # 3. Wikipedia REST Summary API (Beyonder)
    raw = _download("https://en.wikipedia.org/api/rest_v1/page/summary/Beyonder")
    if raw:
        try:
            data = json.loads(raw.decode("utf-8"))
            for key in ("thumbnail", "originalimage"):
                src = (data.get(key) or {}).get("source")
                if isinstance(src, str) and src.startswith("http"):
                    yield src
        except (UnicodeDecodeError, json.JSONDecodeError):
            pass

    # 4. Cosmic backup
    yield "https://commons.wikimedia.org/wiki/Special:FilePath/Pillars_of_Creation_(NIRCam_Image).jpg?width=600"


def _save_avatar_from_url(url: str, email: str, color: tuple[int, int, int]) -> Path:
    AVATAR_DIR.mkdir(parents=True, exist_ok=True)
    is_beyonder = email == BEYONDER_EMAIL
    candidates = _beyonder_avatar_candidates() if is_beyonder else [url, f"https://i.pravatar.cc/256?u={email}"]
    prefix = "beyonder_v2_" if is_beyonder else ""
    for candidate in candidates:
        raw = _download(candidate)
        if not raw:
            continue
        try:
            with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as im:
                im.verify()
            with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG", "WEBP")) as im:
                avatar = ImageOps.fit(
                    ImageOps.exif_transpose(im).convert("RGBA"),
                    (256, 256),
                    method=Image.Resampling.LANCZOS,
                )
                dest = AVATAR_DIR / f"{prefix}{_new_hex()}.png"
                avatar.save(dest, format="PNG")
                return dest
        except Exception:
            continue

    dest = AVATAR_DIR / f"{prefix}{_new_hex()}.png"
    Image.new("RGB", (256, 256), color).save(dest, format="PNG")
    return dest


def _save_post_media(
    seed_id: int,
    *,
    as_gif: bool,
    color: tuple[int, int, int],
    custom_urls: tuple[str, ...] | None = None,
    prefix: str = "",
) -> Path | None:
    POST_IMAGE_DIR.mkdir(parents=True, exist_ok=True)
    if custom_urls:
        candidates = list(custom_urls)
    elif as_gif:
        candidates = [GIF_URLS[(seed_id + offset) % len(GIF_URLS)] for offset in range(3)]
    else:
        candidates = [f"https://picsum.photos/800/600?random={seed_id + 1}"]
    formats = ("GIF",) if as_gif else ("PNG", "JPEG", "WEBP")
    for url in candidates:
        raw = _download(url)
        if not raw:
            continue
        try:
            with Image.open(io.BytesIO(raw), formats=formats) as im:
                im.verify()
            with Image.open(io.BytesIO(raw), formats=formats) as im:
                n_frames = getattr(im, "n_frames", 1)
                if as_gif and 1 < n_frames <= 300 and im.width * im.height * n_frames <= 32_000_000:
                    dest = POST_IMAGE_DIR / f"{prefix}{_new_hex()}.gif"
                    dest.write_bytes(raw)
                    return dest
                if not as_gif and n_frames == 1 and im.width * im.height <= 16_000_000:
                    ext = "jpg" if im.format == "JPEG" else im.format.lower()
                    dest = POST_IMAGE_DIR / f"{prefix}{_new_hex()}.{ext}"
                    ImageOps.exif_transpose(im).save(dest, format=im.format)
                    return dest
        except Exception:
            continue

    if as_gif:
        return None
    dest = POST_IMAGE_DIR / f"{prefix}{_new_hex()}.jpg"
    Image.new("RGB", (800, 600), color).save(dest, format="JPEG", quality=90)
    return dest


def main() -> None:
    rng = random.Random()
    now = time_now()
    photo_salt = rng.randint(1, 1_000_000)

    print(f"Fetching {USER_COUNT} profiles from randomuser.me...", flush=True)
    random_specs = [u for u in _fetch_users(USER_COUNT, rng) if u["email"] != BEYONDER_EMAIL][:USER_COUNT]
    user_specs = [BEYONDER_SPEC, *random_specs]

    # Put Beyonder's posts first (curated cosmic/multiverse media) followed by randomized lorem posts.
    post_specs: list[dict] = []
    for b_idx, (content, as_gif, media_urls) in enumerate(BEYONDER_POSTS):
        post_specs.append(
            {
                "idx": b_idx,
                "is_beyonder": True,
                "media_seed": photo_salt + b_idx,
                "media_urls": media_urls,
                "author_idx": 0,
                "content": content,
                "age_hours": 0.15 + b_idx * 0.85,
                "has_media": media_urls is not None,
                "as_gif": as_gif,
                "color": (rng.randint(40, 120), rng.randint(50, 140), rng.randint(120, 210)),
            }
        )

    other_count = len(user_specs) - 1
    for j in range(POST_COUNT):
        idx = len(BEYONDER_POSTS) + j
        as_gif = j % 4 == 0
        has_media = as_gif or j % 3 == 1
        post_specs.append(
            {
                "idx": idx,
                "is_beyonder": False,
                "media_seed": photo_salt + idx,
                "media_urls": None,
                "author_idx": 1 + (j % max(1, other_count)),
                "content": _lorem_text(rng, min_sentences=1, max_sentences=3, max_chars=255),
                "age_hours": 60.0 + j * 3 if j >= POST_COUNT - 12 else 0.4 + (j * 0.32),
                "has_media": has_media,
                "as_gif": as_gif,
                "color": (rng.randint(30, 120), rng.randint(45, 140), rng.randint(70, 180)),
            }
        )

    with get_session() as session:
        bootstrap_authorization(session)
        user_role = session.exec(select(Role).where(Role.name == USER_ROLE_NAME)).one()
        default_password_hash = hash_password(DEMO_PASSWORD)
        beyonder_password_hash = hash_password(BEYONDER_PASSWORD)

        # Upsert accounts & profiles first (Beyonder is always accounts[0]).
        accounts: list[Account] = []
        profiles_missing_avatar: list[tuple[int, Profile, dict[str, str]]] = []
        for idx, spec in enumerate(user_specs):
            pw_hash = beyonder_password_hash if spec["email"] == BEYONDER_EMAIL else default_password_hash
            account = session.exec(select(Account).where(Account.email == spec["email"])).first()
            if account is None:
                account = Account(
                    email=spec["email"],
                    password_hash=pw_hash,
                    role_id=user_role.id,
                    created_at=now - timedelta(days=max(1, 110 - idx)),
                )
                session.add(account)
                session.flush()
            else:
                account.password_hash = pw_hash

            profile = session.get(Profile, account.id)
            if profile is None:
                profile = Profile(account_id=account.id, display_name=spec["display_name"], bio=spec["bio"])
                session.add(profile)
                session.flush()
            else:
                profile.display_name = spec["display_name"]
                profile.bio = spec["bio"]

            needs_avatar = (
                profile.avatar is None
                or profile.avatar.deleted
                or not (AVATAR_DIR / profile.avatar.path).is_file()
                or (spec["email"] == BEYONDER_EMAIL and not profile.avatar.path.startswith("beyonder_v2_"))
            )
            if needs_avatar:
                if profile.avatar is not None:
                    profile.avatar.deleted = True
                    profile.avatar = None
                    session.flush()
                profiles_missing_avatar.append((idx, profile, spec))

            accounts.append(account)
        session.flush()

        # Download missing avatars concurrently (Beyonder custom, 75% randomuser portraits, 25% distinct Picsum photos).
        if profiles_missing_avatar:
            url_avatar_jobs = [
                (
                    profile,
                    (
                        spec["avatar_url"]
                        if spec["email"] == BEYONDER_EMAIL
                        else (
                            f"https://picsum.photos/400/400?random={photo_salt + 10000 + idx}"
                            if idx % 4 == 3
                            else spec["avatar_url"]
                        )
                    ),
                    spec["email"],
                    (rng.randint(40, 130), rng.randint(60, 150), rng.randint(100, 190)),
                )
                for idx, profile, spec in profiles_missing_avatar
            ]
            print(f"Downloading {len(url_avatar_jobs)} profile avatars...", flush=True)
            with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as pool:
                avatar_paths = list(
                    pool.map(lambda job: _save_avatar_from_url(job[1], job[2], job[3]), url_avatar_jobs)
                )
            for (profile, _, _, _), path in zip(url_avatar_jobs, avatar_paths):
                profile.avatar = UploadedFile(path=path.name)
            session.flush()

        # Upsert posts and fetch post images & GIFs concurrently.
        root_posts: list[tuple[dict, Post]] = []
        media_jobs: list[tuple[Post, int, bool, tuple[int, int, int], tuple[str, ...] | None, str]] = []
        for spec in post_specs:
            author = accounts[spec["author_idx"]]
            created_at = now - timedelta(hours=spec["age_hours"])
            post = session.exec(
                select(Post).where(
                    Post.account_id == author.id,
                    Post.parent_id.is_(None),
                    Post.content == spec["content"],
                )
            ).first()
            if post is None:
                post = Post(account_id=author.id, content=spec["content"], created_at=created_at)
                session.add(post)
                session.flush()

            if spec["has_media"]:
                needs_media = (
                    post.attachment is None
                    or post.attachment.deleted
                    or not Path(post.attachment.path).is_file()
                    or (spec["is_beyonder"] and not Path(post.attachment.path).name.startswith("beyonder_"))
                )
                if needs_media:
                    if post.attachment is not None:
                        post.attachment.deleted = True
                        post.attachment = None
                        session.flush()
                    media_prefix = "beyonder_" if spec["is_beyonder"] else ""
                    media_jobs.append(
                        (post, spec["media_seed"], spec["as_gif"], spec["color"], spec["media_urls"], media_prefix)
                    )

            root_posts.append((spec, post))
        session.flush()

        if media_jobs:
            print(f"Downloading {len(media_jobs)} post images & GIFs...", flush=True)
            with ThreadPoolExecutor(max_workers=DOWNLOAD_WORKERS) as pool:
                media_paths = list(
                    pool.map(
                        lambda job: _save_post_media(
                            job[1],
                            as_gif=job[2],
                            color=job[3],
                            custom_urls=job[4],
                            prefix=job[5],
                        ),
                        media_jobs,
                    )
                )
            for (post, _, _, _, _, _), path in zip(media_jobs, media_paths):
                if path is not None:
                    post.attachment = UploadedFile(path=str(path))
            session.flush()

        # Seed varied likes, bookmarks, comments, and nested replies to showcase Trending.
        existing_likes = {(l.post_id, l.account_id) for l in session.exec(select(PostLike)).all()}
        existing_bms = {(b.post_id, b.account_id) for b in session.exec(select(Bookmark)).all()}
        total_comments = 0

        for spec, post in root_posts:
            idx = spec["idx"]
            created_at = post.created_at
            other_idx = idx - len(BEYONDER_POSTS)
            if spec["is_beyonder"]:
                if idx < 4:
                    n_likes = rng.randint(38, 46)
                    n_bms = rng.randint(12, 16)
                    n_comments = rng.randint(10, 12)
                else:
                    n_likes = rng.randint(14, 24)
                    n_bms = rng.randint(4, 8)
                    n_comments = rng.randint(4, 7)
                reaction_time = min(created_at + timedelta(minutes=12), now)
            elif other_idx >= POST_COUNT - 12:
                n_likes, n_bms, n_comments = rng.randint(2, 6), rng.randint(0, 2), 1 if idx % 3 == 0 else 0
                reaction_time = created_at + timedelta(hours=2)
            elif other_idx in (0, 7, 14):
                n_likes = rng.randint(58, 70)
                n_bms = rng.randint(18, 22)
                n_comments = rng.randint(14, 17)
                reaction_time = min(created_at + timedelta(minutes=15), now)
            else:
                tier = other_idx % 7
                n_likes = [28, 20, 14, 9, 5, 2, 0][tier] + rng.randint(0, 3 if tier < 4 else 0)
                n_bms = [9, 6, 4, 2, 1, 0, 0][tier]
                n_comments = [7, 5, 3, 2, 1, 0, 0][tier]
                reaction_time = min(created_at + timedelta(minutes=15), now)

            for liker in rng.sample(accounts, min(n_likes, len(accounts))):
                if (post.id, liker.id) not in existing_likes:
                    session.add(PostLike(post_id=post.id, account_id=liker.id, created_at=reaction_time))
                    existing_likes.add((post.id, liker.id))

            for bookmarker in rng.sample(accounts, min(n_bms, len(accounts))):
                if (post.id, bookmarker.id) not in existing_bms:
                    session.add(Bookmark(post_id=post.id, account_id=bookmarker.id, created_at=reaction_time))
                    existing_bms.add((post.id, bookmarker.id))

            last_comment: Post | None = None
            for c_idx, commenter in enumerate(rng.sample(accounts, min(n_comments, len(accounts)))):
                c_text = _lorem_text(rng, min_sentences=1, max_sentences=2, max_chars=200)
                c_time = min(created_at + timedelta(minutes=20 + c_idx * 7), now)
                existing_c = session.exec(
                    select(Post).where(Post.account_id == commenter.id, Post.parent_id == post.id)
                ).first()
                if existing_c is None:
                    comment = Post(account_id=commenter.id, parent_id=post.id, content=c_text, created_at=c_time)
                    session.add(comment)
                    session.flush()
                    last_comment = comment
                    total_comments += 1
                else:
                    last_comment = existing_c

            if n_comments >= 5 and last_comment is not None:
                replier = accounts[spec["author_idx"]]
                r_text = _lorem_text(rng, min_sentences=1, max_sentences=2, max_chars=180)
                existing_reply = session.exec(
                    select(Post).where(Post.account_id == replier.id, Post.parent_id == last_comment.id)
                ).first()
                if existing_reply is None:
                    session.add(
                        Post(
                            account_id=replier.id,
                            parent_id=last_comment.id,
                            content=r_text,
                            created_at=min(last_comment.created_at + timedelta(minutes=8), now),
                        )
                    )
                    total_comments += 1

        # Give Beyonder curated bookmarks (excluding his own posts) & accepted friendships with EVERYONE.
        primary = accounts[0]
        other_posts = [p for spec, p in root_posts if not spec["is_beyonder"]]
        for p in other_posts[:12]:
            if (p.id, primary.id) not in existing_bms:
                session.add(Bookmark(post_id=p.id, account_id=primary.id, created_at=now - timedelta(minutes=10)))
                existing_bms.add((p.id, primary.id))

        existing_friendships = {
            frozenset((f.requester_id, f.addressee_id)): f
            for f in session.exec(select(Friendship)).all()
        }
        for idx in range(1, len(accounts)):
            other = accounts[idx]
            pair = frozenset((primary.id, other.id))
            existing_f = existing_friendships.get(pair)
            if existing_f is not None:
                existing_f.status = FriendshipStatus.accepted
                continue
            req, addr = (primary, other) if idx % 2 else (other, primary)
            f = Friendship(
                requester_id=req.id,
                addressee_id=addr.id,
                status=FriendshipStatus.accepted,
                created_at=now - timedelta(hours=max(1, 48 - (idx % 40))),
            )
            session.add(f)
            existing_friendships[pair] = f

        for i in range(1, len(accounts)):
            for offset in (1, 2, 5):
                j = (i + offset) % len(accounts)
                if j == 0 or j == i:
                    continue
                pair = frozenset((accounts[i].id, accounts[j].id))
                if pair in existing_friendships:
                    continue
                status = FriendshipStatus.accepted if (i + j) % 4 != 0 else FriendshipStatus.pending
                f = Friendship(requester_id=accounts[i].id, addressee_id=accounts[j].id, status=status, created_at=now - timedelta(hours=24))
                session.add(f)
                existing_friendships[pair] = f

        # Seed conversations across the primary user and other pairs.
        conv_count = 0
        convo_pairs = [(0, idx) for idx in range(1, 13)] + [(i, i + 1) for i in range(1, 20, 2)]
        for c_idx, (a_idx, b_idx) in enumerate(convo_pairs):
            user_a, user_b = accounts[a_idx], accounts[b_idx]
            u1, u2 = sorted((user_a.id, user_b.id))
            convo = session.exec(select(Conversation).where(Conversation.user1_id == u1, Conversation.user2_id == u2)).first()
            if convo is None:
                convo = Conversation(
                    user1_id=u1,
                    user2_id=u2,
                    creation_date=now - timedelta(hours=12),
                    updated_at=now - timedelta(minutes=8 * (c_idx + 1)),
                )
                session.add(convo)
                session.flush()
                conv_count += 1
            if not session.exec(select(Message).where(Message.conversation_id == convo.id)).first():
                for m_idx in range(rng.randint(3, 6)):
                    sender = user_b if m_idx % 2 == 0 else user_a
                    msg_text = _lorem_text(rng, min_sentences=1, max_sentences=2, max_chars=160)
                    session.add(Message(conversation_id=convo.id, sender_id=sender.id, content=msg_text, created_at=now - timedelta(hours=6 - m_idx)))
            if a_idx == 0 and b_idx <= 3:
                has_notif = session.exec(
                    select(Notification).where(Notification.user_id == primary.id, Notification.conversation_id == convo.id, Notification.type == "message")
                ).first()
                if has_notif is None:
                    other_profile = session.get(Profile, user_b.id)
                    session.add(
                        Notification(
                            user_id=primary.id,
                            actor_id=user_b.id,
                            conversation_id=convo.id,
                            type="message",
                            title=other_profile.display_name if other_profile else "Friend",
                            message="Sent you a message.",
                            is_read=False,
                        )
                    )

        login_email = accounts[1].email if len(accounts) > 1 else accounts[0].email
        seeded_users = len(accounts)
        seeded_posts = len(root_posts)
        session.commit()

    print(
        f"Seeded {seeded_users} users (randomuser.me), {seeded_posts} posts (Picsum/GIFs + lorem), "
        f"{total_comments} comments/replies, bookmarks, friendships, and {conv_count} new conversations."
    )
    print(f"Login: {login_email}")
    print(f"Password: {DEMO_PASSWORD}")


if __name__ == "__main__":
    main()
