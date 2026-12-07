CREATE OR REPLACE FUNCTION platform.create_user_invitation(p_hash bytea, p_name text, p_email text, p_group text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(724809363);
    IF NOT platform.has_group_permission('manage_users') THEN RETURN false; END IF;
    IF EXISTS (
        SELECT 1 FROM platform.user_invitations
        WHERE issuer = current_setting('app.oidc_issuer') AND lower(email) = lower(p_email)
            AND (password_set_at IS NOT NULL OR (revoked_at IS NULL AND expires_at > clock_timestamp()))
    ) THEN
        RAISE unique_violation USING MESSAGE = 'Invitation email already in use';
    END IF;
    INSERT INTO platform.user_invitations (token_hash, issuer, name, email, group_name, invited_by)
    VALUES (p_hash, current_setting('app.oidc_issuer'), p_name, p_email, p_group,
        current_setting('app.user_id')::uuid);
    RETURN true;
END;
$$;
