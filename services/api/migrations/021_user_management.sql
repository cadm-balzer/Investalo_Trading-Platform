CREATE TABLE platform.access_groups (
    name text PRIMARY KEY CHECK (name IN ('admin', 'member'))
);
INSERT INTO platform.access_groups VALUES ('admin'), ('member');

CREATE TABLE platform.group_permissions (
    group_name text REFERENCES platform.access_groups(name),
    permission text NOT NULL,
    PRIMARY KEY (group_name, permission)
);
INSERT INTO platform.group_permissions VALUES ('admin', 'manage_users');

CREATE TABLE platform.user_groups (
    user_id uuid PRIMARY KEY REFERENCES platform.users(id),
    group_name text NOT NULL REFERENCES platform.access_groups(name),
    changed_by uuid NOT NULL REFERENCES platform.users(id),
    changed_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE TABLE platform.user_invitations (
    id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    token_hash bytea NOT NULL UNIQUE CHECK (octet_length(token_hash) = 32),
    issuer text NOT NULL,
    name text NOT NULL CHECK (length(name) BETWEEN 1 AND 100),
    email text NOT NULL CHECK (length(email) BETWEEN 3 AND 254),
    group_name text NOT NULL REFERENCES platform.access_groups(name),
    invited_by uuid NOT NULL REFERENCES platform.users(id),
    created_at timestamptz NOT NULL DEFAULT clock_timestamp(),
    expires_at timestamptz NOT NULL DEFAULT (clock_timestamp() + interval '2 days'),
    password_set_at timestamptz,
    user_id uuid UNIQUE REFERENCES platform.users(id),
    revoked_at timestamptz,
    revoked_by uuid REFERENCES platform.users(id),
    CHECK ((revoked_at IS NULL) = (revoked_by IS NULL)),
    CHECK (user_id IS NULL OR (password_set_at IS NOT NULL AND revoked_at IS NULL))
);

DO $$
DECLARE item text;
BEGIN
    FOREACH item IN ARRAY ARRAY['access_groups', 'group_permissions', 'user_groups', 'user_invitations'] LOOP
        EXECUTE format('ALTER TABLE platform.%I ENABLE ROW LEVEL SECURITY', item);
        EXECUTE format('ALTER TABLE platform.%I FORCE ROW LEVEL SECURITY', item);
        EXECUTE format('CREATE POLICY migration_management ON platform.%I TO investalo_migration '
            'USING (true) WITH CHECK (true)', item);
        EXECUTE format('REVOKE ALL ON platform.%I FROM PUBLIC, investalo_runtime', item);
    END LOOP;
END $$;

CREATE FUNCTION platform.has_group_permission(p_permission text) RETURNS boolean
LANGUAGE sql SECURITY DEFINER STABLE SET search_path = pg_catalog AS $$
    SELECT EXISTS (
        SELECT 1 FROM platform.user_groups g
        JOIN platform.group_permissions p USING (group_name)
        JOIN platform.users u ON u.id = g.user_id AND u.active
        WHERE g.user_id = NULLIF(current_setting('app.user_id', true), '')::uuid
        AND p.permission = p_permission
    );
$$;

CREATE FUNCTION platform.read_user_management()
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    IF NOT platform.has_group_permission('manage_users') THEN RETURN NULL; END IF;
    RETURN jsonb_build_object(
        'users', COALESCE((
            SELECT jsonb_agg(jsonb_build_object('id', g.user_id, 'group', g.group_name,
                'name', i.name, 'email', i.email, 'active', u.active,
                'username', 'invite-' || replace(i.id::text, '-', ''),
                'self', g.user_id = NULLIF(current_setting('app.user_id', true), '')::uuid)
                ORDER BY i.name NULLS FIRST, g.user_id)
            FROM platform.user_groups g JOIN platform.users u ON u.id = g.user_id
            LEFT JOIN platform.user_invitations i ON i.user_id = g.user_id
        ), '[]'::jsonb),
        'invitations', COALESCE((
            SELECT jsonb_agg(jsonb_build_object('id', i.id, 'group', i.group_name, 'name', i.name,
                'email', i.email, 'expires_at', i.expires_at,
                'username', CASE WHEN i.password_set_at IS NOT NULL THEN 'invite-' || replace(i.id::text, '-', '') END,
                'status', CASE
                    WHEN i.password_set_at IS NOT NULL THEN 'mfa_pending'
                    WHEN i.expires_at <= clock_timestamp() THEN 'expired'
                    ELSE 'pending' END) ORDER BY i.created_at DESC)
            FROM platform.user_invitations i WHERE i.user_id IS NULL AND i.revoked_at IS NULL
        ), '[]'::jsonb)
    );
END;
$$;

CREATE FUNCTION platform.create_user_invitation(p_hash bytea, p_name text, p_email text, p_group text)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(724809363);
    IF NOT platform.has_group_permission('manage_users') THEN RETURN false; END IF;
    INSERT INTO platform.user_invitations (token_hash, issuer, name, email, group_name, invited_by)
    VALUES (p_hash, current_setting('app.oidc_issuer'), p_name, p_email, p_group,
        current_setting('app.user_id')::uuid);
    RETURN true;
END;
$$;

CREATE FUNCTION platform.revoke_user_invitation(p_id uuid)
RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
BEGIN
    PERFORM pg_advisory_xact_lock(724809363);
    IF NOT platform.has_group_permission('manage_users') THEN RETURN 'denied'; END IF;
    UPDATE platform.user_invitations SET revoked_at = COALESCE(revoked_at, clock_timestamp()),
        revoked_by = COALESCE(revoked_by, current_setting('app.user_id')::uuid)
    WHERE id = p_id AND user_id IS NULL;
    IF NOT FOUND THEN RETURN 'missing'; END IF;
    RETURN 'ok';
END;
$$;

CREATE FUNCTION platform.change_user_group(p_user uuid, p_group text, p_expected_group text)
RETURNS text LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE current_group text;
BEGIN
    PERFORM pg_advisory_xact_lock(724809363);
    IF NOT platform.has_group_permission('manage_users') THEN RETURN 'denied'; END IF;
    SELECT g.group_name INTO current_group FROM platform.user_groups g
    JOIN platform.users u ON u.id = g.user_id AND u.active WHERE g.user_id = p_user;
    IF NOT FOUND THEN RETURN 'missing'; END IF;
    IF current_group = p_group THEN RETURN 'ok'; END IF;
    IF current_group <> p_expected_group THEN RETURN 'conflict'; END IF;
    IF current_group = 'admin' AND NOT EXISTS (
        SELECT 1 FROM platform.user_groups g JOIN platform.users u ON u.id = g.user_id
        WHERE g.group_name = 'admin' AND g.user_id <> p_user AND u.active
            AND EXISTS (SELECT 1 FROM platform.memberships m WHERE m.user_id = u.id AND m.active)
    ) THEN RETURN 'conflict'; END IF;
    UPDATE platform.user_groups SET group_name = p_group, changed_at = clock_timestamp(),
        changed_by = current_setting('app.user_id')::uuid WHERE user_id = p_user;
    RETURN 'ok';
END;
$$;

-- The token itself is never stored. A username derived from the invitation ID
-- is unique across retries and belongs exclusively to this enrollment path.
CREATE FUNCTION platform.enroll_invitation(p_hash bytea, p_issuer text, p_claim boolean)
RETURNS jsonb LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE invitation platform.user_invitations%ROWTYPE;
BEGIN
    IF p_claim THEN
        PERFORM pg_advisory_xact_lock(724809363);
        UPDATE platform.user_invitations SET password_set_at = clock_timestamp()
        WHERE token_hash = p_hash AND issuer = p_issuer AND expires_at > clock_timestamp()
            AND revoked_at IS NULL AND password_set_at IS NULL
        RETURNING * INTO invitation;
    ELSE
        SELECT * INTO invitation FROM platform.user_invitations
        WHERE token_hash = p_hash AND issuer = p_issuer AND expires_at > clock_timestamp()
            AND revoked_at IS NULL AND password_set_at IS NULL;
    END IF;
    IF NOT FOUND THEN RETURN NULL; END IF;
    RETURN jsonb_build_object('name', invitation.name, 'email', invitation.email,
        'username', 'invite-' || replace(invitation.id::text, '-', ''));
END;
$$;

CREATE FUNCTION platform.link_invited_user(p_id uuid, p_issuer text, p_subject text, p_auth_time bigint)
RETURNS boolean LANGUAGE plpgsql SECURITY DEFINER SET search_path = pg_catalog AS $$
DECLARE invitation platform.user_invitations%ROWTYPE;
DECLARE new_user uuid;
DECLARE new_tenant uuid;
BEGIN
    PERFORM pg_advisory_xact_lock(724809363);
    SELECT * INTO invitation FROM platform.user_invitations
    WHERE id = p_id AND issuer = p_issuer AND password_set_at IS NOT NULL AND revoked_at IS NULL
        AND floor(extract(epoch FROM password_set_at)) <= p_auth_time;
    IF NOT FOUND THEN RETURN false; END IF;
    IF invitation.user_id IS NOT NULL THEN
        RETURN EXISTS (SELECT 1 FROM platform.users WHERE id = invitation.user_id AND active
            AND oidc_issuer = p_issuer AND oidc_subject = p_subject);
    END IF;
    INSERT INTO platform.users (oidc_issuer, oidc_subject) VALUES (p_issuer, p_subject)
    ON CONFLICT (oidc_issuer, oidc_subject) DO NOTHING RETURNING id INTO new_user;
    IF NOT FOUND THEN RETURN false; END IF;
    INSERT INTO platform.tenants (name) VALUES ('Privat · ' || invitation.name) RETURNING id INTO new_tenant;
    INSERT INTO platform.memberships (tenant_id, user_id, role) VALUES (new_tenant, new_user, 'owner');
    INSERT INTO platform.user_groups (user_id, group_name, changed_by)
    VALUES (new_user, invitation.group_name, invitation.invited_by);
    UPDATE platform.user_invitations SET user_id = new_user WHERE id = invitation.id;
    RETURN true;
END;
$$;

REVOKE ALL ON FUNCTION platform.has_group_permission(text), platform.read_user_management(),
    platform.create_user_invitation(bytea, text, text, text), platform.revoke_user_invitation(uuid),
    platform.change_user_group(uuid, text, text), platform.enroll_invitation(bytea, text, boolean),
    platform.link_invited_user(uuid, text, text, bigint) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION platform.has_group_permission(text), platform.read_user_management(),
    platform.create_user_invitation(bytea, text, text, text), platform.revoke_user_invitation(uuid),
    platform.change_user_group(uuid, text, text), platform.enroll_invitation(bytea, text, boolean),
    platform.link_invited_user(uuid, text, text, bigint) TO investalo_runtime;
