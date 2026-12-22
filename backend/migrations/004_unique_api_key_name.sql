DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_constraint WHERE conname = 'uq_api_keys_account_id_name'
    ) THEN
        ALTER TABLE api_keys
            ADD CONSTRAINT uq_api_keys_account_id_name
            UNIQUE (account_id, name);
    END IF;
END $$;
