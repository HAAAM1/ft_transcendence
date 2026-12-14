CREATE TABLE role (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE
);

CREATE TABLE permission (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE role_permission (
    role_id BIGINT NOT NULL REFERENCES role(id) ON DELETE CASCADE,
    permission_id BIGINT NOT NULL REFERENCES permission(id) ON DELETE CASCADE,
    PRIMARY KEY (role_id, permission_id)
);

CREATE TABLE account (
    id BIGSERIAL PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255),
    role_id BIGINT NOT NULL REFERENCES role(id)
);

CREATE TABLE profile (
    user_id BIGINT PRIMARY KEY REFERENCES account(id) ON DELETE CASCADE,
    firstname VARCHAR(100),
    lastname VARCHAR(100),
    birthdate DATE,
    avatar_url VARCHAR(500)
);

CREATE TABLE oauth_account (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    provider VARCHAR(50) NOT NULL,
    provider_account_id VARCHAR(255) NOT NULL,
    UNIQUE (provider, provider_account_id)
);

CREATE TABLE post (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES account(id),
    content TEXT NOT NULL
);

CREATE TABLE comment (
    id BIGSERIAL PRIMARY KEY,
    post_id BIGINT NOT NULL REFERENCES post(id),
    user_id BIGINT NOT NULL REFERENCES account(id),
    content TEXT NOT NULL
);

CREATE TABLE post_like (
    id BIGSERIAL PRIMARY KEY,
    post_id BIGINT NOT NULL REFERENCES post(id) ON DELETE CASCADE,
    user_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    UNIQUE (post_id, user_id)
);

-- this approche might be better, commented here to consider later.
-- CREATE TABLE post_like (
--     post_id BIGINT NOT NULL REFERENCES post(id) ON DELETE CASCADE,
--     user_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
--     PRIMARY KEY (post_id, user_id)
-- );

CREATE TABLE friendship (
    requester_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    addressee_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    status VARCHAR(20) NOT NULL,
    PRIMARY KEY (requester_id, addressee_id),
    CHECK (requester_id <> addressee_id),
    CHECK (status IN ('pending', 'accepted', 'rejected', 'blocked'))
);

CREATE TABLE conversation (
    id BIGSERIAL PRIMARY KEY,
    user1_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    user2_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    CHECK (user1_id < user2_id),
    UNIQUE (user1_id, user2_id)
);

CREATE TABLE message (
    id BIGSERIAL PRIMARY KEY,
    conversation_id BIGINT NOT NULL REFERENCES conversation(id) ON DELETE CASCADE,
    sender_id BIGINT NOT NULL REFERENCES account(id),
    content TEXT NOT NULL
);

CREATE TABLE notification (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    type VARCHAR(50) NOT NULL,
    title VARCHAR(255) NOT NULL,
    message TEXT NOT NULL,
    is_read BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE api_key (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES account(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    key_hash VARCHAR(255) NOT NULL UNIQUE
);
