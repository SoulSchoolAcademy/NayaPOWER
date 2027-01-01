-- REVIEW ONLY / GT-039 / #2823. NOT a registered migration. Do not apply live.
-- Scope: prevent direct untrusted mutations of canonical work and its legacy
-- projection. Existing SELECT is intentionally unchanged (privacy NOT cured).
-- The currently served PI reader needs SELECT; the authorized writer and all
-- legacy/direct callers must be traced and tested before release.
-- No new grants, owner inference, data changes, SECURITY DEFINER or service key.
BEGIN;

ALTER TABLE public.work_items ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.project_intel_items ENABLE ROW LEVEL SECURITY;

-- These exact legacy policies were observed in production metadata 2026-12-17.
DROP POLICY IF EXISTS work_items_ins_anon ON public.work_items;
DROP POLICY IF EXISTS work_items_upd_anon ON public.work_items;
DROP POLICY IF EXISTS work_items_del_anon ON public.work_items;
DROP POLICY IF EXISTS work_items_ins_authenticated ON public.work_items;
DROP POLICY IF EXISTS work_items_upd_authenticated ON public.work_items;
DROP POLICY IF EXISTS work_items_del_authenticated ON public.work_items;
DROP POLICY IF EXISTS project_intel_items_ins_anon ON public.project_intel_items;
DROP POLICY IF EXISTS project_intel_items_upd_anon ON public.project_intel_items;
DROP POLICY IF EXISTS project_intel_items_del_anon ON public.project_intel_items;
DROP POLICY IF EXISTS project_intel_items_ins_authenticated ON public.project_intel_items;
DROP POLICY IF EXISTS project_intel_items_upd_authenticated ON public.project_intel_items;
DROP POLICY IF EXISTS project_intel_items_del_authenticated ON public.project_intel_items;

-- RLS does not cover TRUNCATE. Remove privilege paths as well as policies.
REVOKE INSERT, UPDATE, DELETE, TRUNCATE, REFERENCES, TRIGGER
  ON TABLE public.work_items, public.project_intel_items
  FROM PUBLIC, anon, authenticated;

-- Fail closed if the real catalog differs from the observed model. Inherited
-- roles or column-level grants must be explicitly reconciled, not silently
-- accepted. This check does not attest RPC/view/server authority.
DO $$
DECLARE
  t text;
  r text;
  p text;
BEGIN
  FOREACH t IN ARRAY ARRAY['public.work_items','public.project_intel_items'] LOOP
    FOREACH r IN ARRAY ARRAY['anon','authenticated'] LOOP
      FOREACH p IN ARRAY ARRAY['INSERT','UPDATE','DELETE','TRUNCATE','REFERENCES','TRIGGER'] LOOP
        IF pg_catalog.has_table_privilege(r,t,p) THEN
          RAISE EXCEPTION 'GT039 residual table privilege: % % %', r,t,p;
        END IF;
      END LOOP;
      FOREACH p IN ARRAY ARRAY['INSERT','UPDATE','REFERENCES'] LOOP
        IF pg_catalog.has_any_column_privilege(r,t,p) THEN
          RAISE EXCEPTION 'GT039 residual column privilege: % % %', r,t,p;
        END IF;
      END LOOP;
      IF NOT pg_catalog.has_table_privilege(r,t,'SELECT') THEN
        RAISE EXCEPTION 'GT039 expected existing read grant missing: % %',r,t;
      END IF;
    END LOOP;
    -- Preserve the existing internal role's access; never mint service grants.
    FOREACH p IN ARRAY ARRAY['SELECT','INSERT','UPDATE','DELETE'] LOOP
      IF NOT pg_catalog.has_table_privilege('service_role',t,p) THEN
        RAISE EXCEPTION 'GT039 expected existing service privilege missing: % %',t,p;
      END IF;
    END LOOP;
  END LOOP;
  IF EXISTS (
    SELECT 1 FROM pg_catalog.pg_policies
     WHERE schemaname='public'
       AND tablename IN ('work_items','project_intel_items')
       AND cmd IN ('ALL','INSERT','UPDATE','DELETE')
       AND (roles && ARRAY['public','anon','authenticated']::name[])
  ) THEN
     RAISE EXCEPTION 'GT039 unexpected client mutation policy remains';
  END IF;
END $$;
COMMIT;
