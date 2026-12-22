CREATE INDEX IF NOT EXISTS ix_posts_created_at
    ON posts (created_at);

CREATE INDEX IF NOT EXISTS ix_posts_account_feed
    ON posts (account_id, society_id, parent_id, created_at, id);

CREATE INDEX IF NOT EXISTS ix_posts_society_feed
    ON posts (society_id, parent_id, created_at, id);

CREATE INDEX IF NOT EXISTS ix_posts_parent_created
    ON posts (parent_id, created_at, id);

CREATE INDEX IF NOT EXISTS ix_bookmarks_account_created
    ON bookmarks (account_id, created_at, id);

CREATE INDEX IF NOT EXISTS ix_bookmarks_created_post
    ON bookmarks (created_at, post_id);

CREATE INDEX IF NOT EXISTS ix_post_likes_account_post
    ON post_likes (account_id, post_id);

CREATE INDEX IF NOT EXISTS ix_post_likes_created_post
    ON post_likes (created_at, post_id);

CREATE INDEX IF NOT EXISTS ix_societies_public_created
    ON societies (is_public, created_at, id);

CREATE INDEX IF NOT EXISTS ix_societies_created
    ON societies (created_at, id);

CREATE INDEX IF NOT EXISTS ix_society_members_society_joined
    ON society_members (society_id, joined_at, id);

CREATE INDEX IF NOT EXISTS ix_society_members_account_society
    ON society_members (account_id, society_id);
