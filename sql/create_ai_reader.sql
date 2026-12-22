
-- Create a dedicated, non-administrative AI reader.
CREATE USER agrolens_ai_reader
PASSWORD 'REPLACE_WITH_YOUR_STRONG_PASSWORD'
NOCREATEDB
NOCREATEUSER;


-- Allow access to the analytics schema.
GRANT USAGE ON SCHEMA analytics
TO agrolens_ai_reader;

-- Read access to existing analytics tables.
GRANT SELECT ON ALL TABLES IN SCHEMA analytics
TO agrolens_ai_reader;

-- Read access to current and future analytics tables.
GRANT SELECT FOR TABLES IN SCHEMA analytics
TO agrolens_ai_reader;
