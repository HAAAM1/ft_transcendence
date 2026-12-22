ALTER TABLE posts
    ADD COLUMN IF NOT EXISTS parent_id BIGINT REFERENCES posts(id) ON DELETE CASCADE;

CREATE INDEX IF NOT EXISTS ix_posts_parent_id ON posts (parent_id);

DO $$
BEGIN
    IF EXISTS (
        SELECT 1
        FROM information_schema.tables
        WHERE table_schema = 'public' AND table_name = 'comments'
    ) THEN
        CREATE TEMP TABLE _comment_post_map (
            old_comment_id BIGINT PRIMARY KEY,
            new_post_id BIGINT NOT NULL
        ) ON COMMIT DROP;

        WITH inserted_comments AS (
            INSERT INTO posts (account_id, parent_id, society_id, content, created_at)
            SELECT
                c.user_id,
                c.post_id,
                p.society_id,
                c.content,
                c.creation_date
            FROM comments c
            JOIN posts p ON p.id = c.post_id
            ORDER BY c.id
            RETURNING id
        ),
        ordered_old AS (
            SELECT c.id AS old_comment_id, ROW_NUMBER() OVER (ORDER BY c.id) AS rn
            FROM comments c
            JOIN posts p ON p.id = c.post_id
        ),
        ordered_new AS (
            SELECT id AS new_post_id, ROW_NUMBER() OVER (ORDER BY id) AS rn
            FROM inserted_comments
        )
        INSERT INTO _comment_post_map (old_comment_id, new_post_id)
        SELECT o.old_comment_id, n.new_post_id
        FROM ordered_old o
        JOIN ordered_new n ON n.rn = o.rn;

        IF EXISTS (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema = 'public' AND table_name = 'replies'
        ) THEN
            INSERT INTO posts (account_id, parent_id, society_id, content, created_at)
            SELECT
                r.user_id,
                m.new_post_id,
                p.society_id,
                r.content,
                r.creation_date
            FROM replies r
            JOIN _comment_post_map m ON m.old_comment_id = r.comment_id
            JOIN posts p ON p.id = m.new_post_id
            ORDER BY r.id;
        END IF;
    END IF;
END $$;

DROP TABLE IF EXISTS replies;
DROP TABLE IF EXISTS comments;
