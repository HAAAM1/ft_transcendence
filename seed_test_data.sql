-- Standalone, repeatable local test data for ft_transcendence.
--
-- Run from the repository root:
--   psql -h localhost -p 5432 -U postgres -d ft_transcendence -W \
--     -v ON_ERROR_STOP=1 -f seed_test_data.sql
-- When prompted, enter the PostgreSQL password (for example: change_me).
--
-- Test account password for all ten seeded accounts: Seed-password-123
-- Alice's test API key: seed-local-api-key-change-me
-- This script adds or refreshes its own marked records; it does not delete data.

\set ON_ERROR_STOP on

BEGIN;

DO $$
DECLARE
    user_role_id BIGINT;
    admin_role_id BIGINT;
    seeded_account_ids BIGINT[] := ARRAY[]::BIGINT[];
    seeded_emails TEXT[] := ARRAY[
        'alice.seed@example.test', 'bob.seed@example.test',
        'carol.seed@example.test', 'dave.seed@example.test',
        'erin.seed@example.test', 'frank.seed@example.test',
        'grace.seed@example.test', 'heidi.seed@example.test',
        'ivan.seed@example.test', 'judy.seed@example.test'
    ];
    seeded_names TEXT[] := ARRAY[
        'Seed Alice', 'Seed Bob', 'Seed Carol', 'Seed Dave', 'Seed Erin',
        'Seed Frank', 'Seed Grace', 'Seed Heidi', 'Seed Ivan', 'Seed Judy'
    ];
    seed_index INTEGER;
    seeded_account_id BIGINT;
    alice_id BIGINT;
    bob_id BIGINT;
    carol_id BIGINT;
    public_society_id BIGINT;
    private_society_id BIGINT;
    public_post_id BIGINT;
    bob_comment_id BIGINT;
    extra_post_id BIGINT;
    extra_comment_id BIGINT;
    comment_parent_id BIGINT;
    commenter_id BIGINT;
    desired_author_id BIGINT;
    post_author_id BIGINT;
    reaction_account_id BIGINT;
    post_index INTEGER;
    target_conversation_id BIGINT;
    seeded_password_hash TEXT := '$argon2id$v=19$m=65536,t=3,p=4$SpsZXKgfELvmHmkvKj+JrA$5N4c+7bMzWXDGg27mr7sko1qFpTYXbrD8iF5SqFIj5o';
BEGIN
    -- Roles and permissions let authorization relationships be inspected too.
    INSERT INTO role (name) VALUES ('USER'), ('ADMIN')
    ON CONFLICT (name) DO NOTHING;

    SELECT id INTO user_role_id FROM role WHERE name = 'USER';
    SELECT id INTO admin_role_id FROM role WHERE name = 'ADMIN';

    INSERT INTO permission (name) VALUES
        ('accounts.read'),
        ('profiles.read'),
        ('posts.create'),
        ('posts.read'),
        ('posts.delete'),
        ('comments.create'),
        ('comments.read'),
        ('friendships.read'),
        ('messages.create'),
        ('messages.read'),
        ('societies.read')
    ON CONFLICT (name) DO NOTHING;

    INSERT INTO role_permission (role_id, permission_id)
    SELECT user_role_id, p.id
    FROM permission p
    WHERE p.name IN (
        'accounts.read', 'profiles.read', 'posts.create', 'posts.read',
        'posts.delete', 'comments.create', 'comments.read', 'friendships.read',
        'messages.create', 'messages.read', 'societies.read'
    )
    ON CONFLICT DO NOTHING;

    INSERT INTO role_permission (role_id, permission_id)
    SELECT admin_role_id, p.id
    FROM permission p
    WHERE p.name IN ('accounts.read', 'profiles.read', 'posts.read', 'posts.delete')
    ON CONFLICT DO NOTHING;

    -- Ten accounts and profiles with a password hash the application verifies.
    FOR seed_index IN 1..array_length(seeded_emails, 1) LOOP
        INSERT INTO accounts (email, password_hash, role_id, created_at)
        VALUES (
            seeded_emails[seed_index],
            seeded_password_hash,
            user_role_id,
            now()
        )
        ON CONFLICT (email) DO UPDATE
            SET password_hash = EXCLUDED.password_hash,
                role_id = EXCLUDED.role_id
        RETURNING id INTO seeded_account_id;

        seeded_account_ids := array_append(seeded_account_ids, seeded_account_id);
        INSERT INTO profiles (account_id, display_name, bio)
        VALUES (
            seeded_account_id,
            seeded_names[seed_index],
            format('Seeded local test account %s', seed_index)
        )
        ON CONFLICT (account_id) DO UPDATE
            SET display_name = EXCLUDED.display_name,
                bio = EXCLUDED.bio;
    END LOOP;

    alice_id := seeded_account_ids[1];
    bob_id := seeded_account_ids[2];
    carol_id := seeded_account_ids[3];

    -- Public and private societies with owner/member links.
    INSERT INTO societies (
        name, description, is_public, owner_id, created_at, updated_at
    )
    VALUES (
        'Seed Public Society', 'Public society for local API testing', TRUE,
        alice_id, now(), now()
    )
    ON CONFLICT (name) DO UPDATE
        SET description = EXCLUDED.description,
            is_public = EXCLUDED.is_public,
            owner_id = EXCLUDED.owner_id,
            updated_at = now()
    RETURNING id INTO public_society_id;

    INSERT INTO societies (
        name, description, is_public, owner_id, created_at, updated_at
    )
    VALUES (
        'Seed Private Society', 'Private society for local API testing', FALSE,
        alice_id, now(), now()
    )
    ON CONFLICT (name) DO UPDATE
        SET description = EXCLUDED.description,
            is_public = EXCLUDED.is_public,
            owner_id = EXCLUDED.owner_id,
            updated_at = now()
    RETURNING id INTO private_society_id;

    INSERT INTO society_members (society_id, account_id, role, joined_at)
    SELECT
        public_society_id,
        member_account_id,
        CASE
            WHEN member_account_id = alice_id
                THEN 'owner'::societyrole
            ELSE 'member'::societyrole
        END,
        now()
    FROM unnest(seeded_account_ids) AS members(member_account_id)
    UNION ALL
    SELECT private_society_id, alice_id, 'owner'::societyrole, now()
    UNION ALL
    SELECT private_society_id, carol_id, 'member'::societyrole, now()
    ON CONFLICT (society_id, account_id) DO UPDATE
        SET role = EXCLUDED.role;

    -- Posts form a top-level post -> comment -> nested comment chain.
    SELECT id INTO public_post_id
    FROM posts
    WHERE account_id = alice_id
      AND society_id IS NULL
      AND parent_id IS NULL
      AND content = 'Seed public post: welcome to the feed'
    ORDER BY id
    LIMIT 1;
    IF public_post_id IS NULL THEN
        INSERT INTO posts (account_id, content, created_at)
        VALUES (alice_id, 'Seed public post: welcome to the feed', now())
        RETURNING id INTO public_post_id;
    END IF;

    SELECT id INTO bob_comment_id
    FROM posts
    WHERE account_id = bob_id
      AND parent_id = public_post_id
      AND content = 'Seed comment: this is a comment on the public post'
    ORDER BY id
    LIMIT 1;
    IF bob_comment_id IS NULL THEN
        INSERT INTO posts (account_id, parent_id, content, created_at)
        VALUES (
            bob_id,
            public_post_id,
            'Seed comment: this is a comment on the public post',
            now()
        )
        RETURNING id INTO bob_comment_id;
    END IF;

    -- Add one hundred public feed posts. Every account other than the author
    -- adds a nested comment, like, and bookmark, creating a broad relation graph.
    -- Fixed marker text makes rerunning this file idempotent.
    FOR post_index IN 1..100 LOOP
        desired_author_id := seeded_account_ids[((post_index - 1) % 10) + 1];

        SELECT id, account_id INTO extra_post_id, post_author_id
        FROM posts
        WHERE society_id IS NULL
          AND parent_id IS NULL
          AND content = format('Seed feed post %s: pagination and joins', post_index)
        ORDER BY id
        LIMIT 1;
        IF extra_post_id IS NULL THEN
            post_author_id := desired_author_id;
            INSERT INTO posts (account_id, content, created_at)
            VALUES (
                post_author_id,
                format('Seed feed post %s: pagination and joins', post_index),
                now()
            )
            RETURNING id INTO extra_post_id;
        END IF;

        comment_parent_id := extra_post_id;
        FOREACH commenter_id IN ARRAY seeded_account_ids LOOP
            IF commenter_id <> post_author_id THEN
                SELECT id INTO extra_comment_id
                FROM posts
                WHERE account_id = commenter_id
                  AND parent_id = comment_parent_id
                  AND content = format(
                      'Seed chain comment %s from account %s',
                      post_index,
                      commenter_id
                  )
                ORDER BY id
                LIMIT 1;
                IF extra_comment_id IS NULL THEN
                    INSERT INTO posts (account_id, parent_id, content, created_at)
                    VALUES (
                        commenter_id,
                        comment_parent_id,
                        format(
                            'Seed chain comment %s from account %s',
                            post_index,
                            commenter_id
                        ),
                        now()
                    )
                    RETURNING id INTO extra_comment_id;
                END IF;

                -- Each comment receives a reaction from another account.
                FOREACH reaction_account_id IN ARRAY seeded_account_ids LOOP
                    IF reaction_account_id <> commenter_id
                       AND reaction_account_id <> post_author_id THEN
                        INSERT INTO post_likes (post_id, account_id, created_at)
                        VALUES (extra_comment_id, reaction_account_id, now())
                        ON CONFLICT (post_id, account_id) DO NOTHING;
                        INSERT INTO bookmarks (post_id, account_id, created_at)
                        VALUES (extra_comment_id, reaction_account_id, now())
                        ON CONFLICT (post_id, account_id) DO NOTHING;
                        EXIT;
                    END IF;
                END LOOP;

                INSERT INTO post_likes (post_id, account_id, created_at)
                VALUES (extra_post_id, commenter_id, now())
                ON CONFLICT (post_id, account_id) DO NOTHING;
                INSERT INTO bookmarks (post_id, account_id, created_at)
                VALUES (extra_post_id, commenter_id, now())
                ON CONFLICT (post_id, account_id) DO NOTHING;
                comment_parent_id := extra_comment_id;
            END IF;
        END LOOP;
    END LOOP;

    IF NOT EXISTS (
        SELECT 1 FROM posts
        WHERE account_id = carol_id
          AND parent_id = bob_comment_id
          AND content = 'Seed nested comment: a reply to Bob'
    ) THEN
        INSERT INTO posts (account_id, parent_id, content, created_at)
        VALUES (
            carol_id,
            bob_comment_id,
            'Seed nested comment: a reply to Bob',
            now()
        );
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM posts
        WHERE account_id = bob_id
          AND society_id = public_society_id
          AND parent_id IS NULL
          AND content = 'Seed public society post'
    ) THEN
        INSERT INTO posts (account_id, society_id, content, created_at)
        VALUES (bob_id, public_society_id, 'Seed public society post', now());
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM posts
        WHERE account_id = carol_id
          AND society_id = private_society_id
          AND parent_id IS NULL
          AND content = 'Seed private society post'
    ) THEN
        INSERT INTO posts (account_id, society_id, content, created_at)
        VALUES (carol_id, private_society_id, 'Seed private society post', now());
    END IF;

    -- Friendship rows cover both accepted and pending states.
    IF NOT EXISTS (
        SELECT 1 FROM friendships
        WHERE (requester_id = alice_id AND addressee_id = bob_id)
           OR (requester_id = bob_id AND addressee_id = alice_id)
    ) THEN
        INSERT INTO friendships (requester_id, addressee_id, status, created_at)
        VALUES (alice_id, bob_id, 'accepted', now());
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM friendships
        WHERE (requester_id = alice_id AND addressee_id = carol_id)
           OR (requester_id = carol_id AND addressee_id = alice_id)
    ) THEN
        INSERT INTO friendships (requester_id, addressee_id, status, created_at)
        VALUES (alice_id, carol_id, 'pending', now());
    END IF;

    -- Give every seeded account an accepted friendship with the next account.
    FOR seed_index IN 1..array_length(seeded_account_ids, 1) LOOP
        IF NOT EXISTS (
            SELECT 1 FROM friendships
            WHERE (requester_id = seeded_account_ids[seed_index]
                   AND addressee_id = seeded_account_ids[(seed_index % 10) + 1])
               OR (requester_id = seeded_account_ids[(seed_index % 10) + 1]
                   AND addressee_id = seeded_account_ids[seed_index])
        ) THEN
            INSERT INTO friendships (requester_id, addressee_id, status, created_at)
            VALUES (
                seeded_account_ids[seed_index],
                seeded_account_ids[(seed_index % 10) + 1],
                'accepted',
                now()
            );
        END IF;
    END LOOP;

    -- Likes and bookmarks exercise their post/account foreign keys.
    FOREACH reaction_account_id IN ARRAY seeded_account_ids LOOP
        IF reaction_account_id <> alice_id THEN
            INSERT INTO post_likes (post_id, account_id, created_at)
            VALUES (public_post_id, reaction_account_id, now())
            ON CONFLICT (post_id, account_id) DO NOTHING;
            INSERT INTO bookmarks (post_id, account_id, created_at)
            VALUES (public_post_id, reaction_account_id, now())
            ON CONFLICT (post_id, account_id) DO NOTHING;
        END IF;
    END LOOP;

    -- Direct conversation with messages from both participants.
    SELECT id INTO target_conversation_id
    FROM conversations
    WHERE user1_id = LEAST(alice_id, bob_id)
      AND user2_id = GREATEST(alice_id, bob_id);
    IF target_conversation_id IS NULL THEN
        INSERT INTO conversations (user1_id, user2_id, creation_date, updated_at)
        VALUES (
            LEAST(alice_id, bob_id),
            GREATEST(alice_id, bob_id),
            now(),
            now()
        )
        RETURNING id INTO target_conversation_id;
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM messages
        WHERE messages.conversation_id = target_conversation_id
          AND sender_id = alice_id
          AND content = 'Seed message from Alice'
    ) THEN
        INSERT INTO messages (conversation_id, sender_id, content, created_at)
        VALUES (target_conversation_id, alice_id, 'Seed message from Alice', now());
    END IF;
    IF NOT EXISTS (
        SELECT 1 FROM messages
        WHERE messages.conversation_id = target_conversation_id
          AND sender_id = bob_id
          AND content = 'Seed reply from Bob'
    ) THEN
        INSERT INTO messages (conversation_id, sender_id, content, created_at)
        VALUES (target_conversation_id, bob_id, 'Seed reply from Bob', now());
    END IF;

    -- Notification, external identity, and API key examples.
    IF NOT EXISTS (
        SELECT 1 FROM notifications
        WHERE user_id = alice_id AND title = 'Seed notification'
    ) THEN
        INSERT INTO notifications (user_id, type, title, message, is_read, creation_date)
        VALUES (
            alice_id,
            'system',
            'Seed notification',
            'This notification was inserted by seed_test_data.sql.',
            FALSE,
            now()
        );
    END IF;

    INSERT INTO external_identities (provider, provider_user_id, account_id)
    VALUES ('seed', 'alice-seed-001', alice_id)
    ON CONFLICT (provider_user_id) DO UPDATE
        SET account_id = EXCLUDED.account_id,
            provider = EXCLUDED.provider;

    IF EXISTS (
        SELECT 1 FROM api_keys
        WHERE account_id = alice_id AND name = 'local-seed-key'
    ) THEN
        UPDATE api_keys
        SET key_hash = '769f8251add69e776d86811cf1b5cd0257334f9e7e98940cd6f3bd4e6b17dd2d'
        WHERE account_id = alice_id AND name = 'local-seed-key';
    ELSE
        INSERT INTO api_keys (name, key_hash, account_id, created_at)
        VALUES (
            'local-seed-key',
            '769f8251add69e776d86811cf1b5cd0257334f9e7e98940cd6f3bd4e6b17dd2d',
            alice_id,
            now()
        );
    END IF;

    RAISE NOTICE 'Seed data ready for ten accounts; Alice %, Bob %, Carol %', alice_id, bob_id, carol_id;
    RAISE NOTICE 'Added or reused 100 public posts with comment chains, likes, and bookmarks.';
END $$;

COMMIT;
