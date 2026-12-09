CREATE TABLE platform.account_profiles (
    user_id uuid PRIMARY KEY REFERENCES platform.users(id),
    nickname text CHECK (length(nickname) BETWEEN 1 AND 40 AND nickname !~ '[[:cntrl:]]')
);

ALTER TABLE platform.account_profiles ENABLE ROW LEVEL SECURITY;
ALTER TABLE platform.account_profiles FORCE ROW LEVEL SECURITY;
CREATE POLICY own_profile ON platform.account_profiles TO investalo_runtime
    USING (user_id = NULLIF(current_setting('app.user_id', true), '')::uuid)
    WITH CHECK (user_id = NULLIF(current_setting('app.user_id', true), '')::uuid);
CREATE POLICY migration_management ON platform.account_profiles TO investalo_migration
    USING (true) WITH CHECK (true);
REVOKE ALL ON platform.account_profiles FROM PUBLIC, investalo_runtime;
GRANT SELECT, INSERT ON platform.account_profiles TO investalo_runtime;
GRANT UPDATE (nickname) ON platform.account_profiles TO investalo_runtime;

CREATE FUNCTION platform.invitation_email_reserved(p_email text)
RETURNS boolean LANGUAGE sql SECURITY DEFINER SET search_path = pg_catalog AS $$
    SELECT EXISTS (
        SELECT 1 FROM platform.user_invitations
        WHERE issuer = current_setting('app.oidc_issuer') AND lower(email) = lower(p_email)
          AND user_id IS NULL
          AND (password_set_at IS NOT NULL OR (revoked_at IS NULL AND expires_at > clock_timestamp()))
    );
$$;
REVOKE ALL ON FUNCTION platform.invitation_email_reserved(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.invitation_email_reserved(text) TO investalo_runtime;

CREATE OR REPLACE FUNCTION platform.create_user_invitation(p_hash bytea, p_name text, p_email text, p_group text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(724809363);
    IF NOT platform.has_group_permission('manage_users') THEN RETURN false; END IF;
    IF platform.invitation_email_reserved(p_email) THEN
        RAISE unique_violation USING MESSAGE = 'Invitation email already in use';
    END IF;
    INSERT INTO platform.user_invitations (token_hash, issuer, name, email, group_name, invited_by)
    VALUES (p_hash, current_setting('app.oidc_issuer'), p_name, p_email, p_group,
        current_setting('app.user_id')::uuid);
    RETURN true;
END;
$$;

CREATE FUNCTION platform.account_login_matches(p_username text)
RETURNS boolean LANGUAGE sql SECURITY DEFINER STABLE SET search_path = pg_catalog AS $$
    SELECT COALESCE((
        SELECT CASE WHEN i.id IS NULL THEN p_username = 'pilot'
                    ELSE p_username = 'invite-' || replace(i.id::text, '-', '') END
        FROM platform.user_groups g
        JOIN platform.users u ON u.id = g.user_id AND u.active
        LEFT JOIN platform.user_invitations i ON i.user_id = u.id
        WHERE u.id = NULLIF(current_setting('app.user_id', true), '')::uuid
          AND u.oidc_issuer = current_setting('app.oidc_issuer')
          AND u.oidc_subject = current_setting('app.oidc_subject')
    ), false);
$$;
REVOKE ALL ON FUNCTION platform.account_login_matches(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.account_login_matches(text) TO investalo_runtime;
