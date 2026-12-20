"""Import every ORM model so SQLModel registers all tables before schema creation."""

from ft_transcendence.app.features.authorization import model as authorization
from ft_transcendence.app.features.profiles import model as profiles
from ft_transcendence.app.features.accounts import model as accounts
from ft_transcendence.app.features.auth import model as auth
from ft_transcendence.app.features.posts import model as posts
from ft_transcendence.app.features.comments import model as comments
from ft_transcendence.app.features.replies import model as replies
from ft_transcendence.app.features.likes import model as likes
from ft_transcendence.app.features.bookmarks import model as bookmarks
from ft_transcendence.app.features.friends import model as follows
from ft_transcendence.app.features.messages import model as messages
from ft_transcendence.app.features.notifications import model as notifications
from ft_transcendence.app.features.uploads import model as uploads
from ft_transcendence.app.features.api_keys import model as api_keys
from ft_transcendence.app.features.societies import model as societies
