-- Clinic database schema.

CREATE TABLE public.appointments (
    id integer NOT NULL,
    patient_id integer NOT NULL,
    doctor_id integer NOT NULL,
    service_id integer,
    starts_at timestamp with time zone NOT NULL,
    ends_at timestamp with time zone NOT NULL,
    status text DEFAULT 'დაჯავშნილი'::text NOT NULL,
    channel text DEFAULT 'AI რეცეპციონისტი'::text NOT NULL,
    notes text,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT appointments_channel_check CHECK ((channel = ANY (ARRAY['AI რეცეპციონისტი'::text, 'ტელეფონი'::text, 'ადგილზე'::text, 'ვებგვერდი'::text]))),
    CONSTRAINT appointments_check CHECK ((ends_at > starts_at)),
    CONSTRAINT appointments_status_check CHECK ((status = ANY (ARRAY['დაჯავშნილი'::text, 'დადასტურებული'::text, 'დასრულებული'::text, 'გაუქმებული'::text, 'არ გამოცხადდა'::text])))
);

CREATE SEQUENCE public.appointments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.appointments_id_seq OWNED BY public.appointments.id;

CREATE TABLE public.clinic_info (
    id integer NOT NULL,
    name text NOT NULL,
    address text NOT NULL,
    phone text NOT NULL,
    email text,
    website text,
    opening_hours text NOT NULL,
    emergency_note text,
    parking text
);

CREATE SEQUENCE public.clinic_info_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.clinic_info_id_seq OWNED BY public.clinic_info.id;

CREATE TABLE public.clinic_policies (
    id integer NOT NULL,
    code text NOT NULL,
    title text NOT NULL,
    content text NOT NULL
);

CREATE SEQUENCE public.clinic_policies_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.clinic_policies_id_seq OWNED BY public.clinic_policies.id;

CREATE TABLE public.departments (
    id integer NOT NULL,
    code text NOT NULL,
    name text NOT NULL,
    description text,
    floor integer
);

CREATE SEQUENCE public.departments_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.departments_id_seq OWNED BY public.departments.id;

CREATE TABLE public.doctor_schedules (
    id integer NOT NULL,
    doctor_id integer NOT NULL,
    day_of_week smallint NOT NULL,
    start_time time without time zone NOT NULL,
    end_time time without time zone NOT NULL,
    slot_minutes integer DEFAULT 30 NOT NULL,
    CONSTRAINT doctor_schedules_check CHECK ((end_time > start_time)),
    CONSTRAINT doctor_schedules_day_of_week_check CHECK (((day_of_week >= 1) AND (day_of_week <= 7)))
);

CREATE SEQUENCE public.doctor_schedules_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.doctor_schedules_id_seq OWNED BY public.doctor_schedules.id;

CREATE TABLE public.doctor_services (
    doctor_id integer NOT NULL,
    service_id integer NOT NULL
);

CREATE TABLE public.doctors (
    id integer NOT NULL,
    department_id integer NOT NULL,
    first_name text NOT NULL,
    last_name text NOT NULL,
    title text,
    specialty text NOT NULL,
    years_experience integer,
    languages text[] DEFAULT '{ქართული}'::text[] NOT NULL,
    bio text,
    consultation_fee numeric(8,2) NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);

CREATE SEQUENCE public.doctors_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.doctors_id_seq OWNED BY public.doctors.id;

CREATE TABLE public.faqs (
    id integer NOT NULL,
    category text NOT NULL,
    question text NOT NULL,
    answer text NOT NULL
);

CREATE SEQUENCE public.faqs_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.faqs_id_seq OWNED BY public.faqs.id;

CREATE TABLE public.insurance_providers (
    id integer NOT NULL,
    name text NOT NULL,
    coverage_note text,
    is_active boolean DEFAULT true NOT NULL
);

CREATE SEQUENCE public.insurance_providers_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.insurance_providers_id_seq OWNED BY public.insurance_providers.id;

CREATE TABLE public.patients (
    id integer NOT NULL,
    first_name text NOT NULL,
    last_name text NOT NULL,
    personal_id text,
    date_of_birth date,
    gender text,
    phone text NOT NULL,
    email text,
    preferred_language text DEFAULT 'ქართული'::text NOT NULL,
    insurance_provider_id integer,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT patients_gender_check CHECK ((gender = ANY (ARRAY['მამრობითი'::text, 'მდედრობითი'::text, 'სხვა'::text])))
);

CREATE SEQUENCE public.patients_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.patients_id_seq OWNED BY public.patients.id;

CREATE TABLE public.services (
    id integer NOT NULL,
    department_id integer,
    code text NOT NULL,
    name text NOT NULL,
    description text,
    preparation text,
    duration_minutes integer NOT NULL,
    price numeric(8,2) NOT NULL,
    currency text DEFAULT 'ლარი'::text NOT NULL,
    requires_referral boolean DEFAULT false NOT NULL,
    is_active boolean DEFAULT true NOT NULL
);

CREATE SEQUENCE public.services_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;

ALTER SEQUENCE public.services_id_seq OWNED BY public.services.id;

ALTER TABLE ONLY public.appointments ALTER COLUMN id SET DEFAULT nextval('public.appointments_id_seq'::regclass);

ALTER TABLE ONLY public.clinic_info ALTER COLUMN id SET DEFAULT nextval('public.clinic_info_id_seq'::regclass);

ALTER TABLE ONLY public.clinic_policies ALTER COLUMN id SET DEFAULT nextval('public.clinic_policies_id_seq'::regclass);

ALTER TABLE ONLY public.departments ALTER COLUMN id SET DEFAULT nextval('public.departments_id_seq'::regclass);

ALTER TABLE ONLY public.doctor_schedules ALTER COLUMN id SET DEFAULT nextval('public.doctor_schedules_id_seq'::regclass);

ALTER TABLE ONLY public.doctors ALTER COLUMN id SET DEFAULT nextval('public.doctors_id_seq'::regclass);

ALTER TABLE ONLY public.faqs ALTER COLUMN id SET DEFAULT nextval('public.faqs_id_seq'::regclass);

ALTER TABLE ONLY public.insurance_providers ALTER COLUMN id SET DEFAULT nextval('public.insurance_providers_id_seq'::regclass);

ALTER TABLE ONLY public.patients ALTER COLUMN id SET DEFAULT nextval('public.patients_id_seq'::regclass);

ALTER TABLE ONLY public.services ALTER COLUMN id SET DEFAULT nextval('public.services_id_seq'::regclass);

ALTER TABLE ONLY public.appointments
    ADD CONSTRAINT appointments_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.clinic_info
    ADD CONSTRAINT clinic_info_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.clinic_policies
    ADD CONSTRAINT clinic_policies_code_key UNIQUE (code);

ALTER TABLE ONLY public.clinic_policies
    ADD CONSTRAINT clinic_policies_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.departments
    ADD CONSTRAINT departments_code_key UNIQUE (code);

ALTER TABLE ONLY public.departments
    ADD CONSTRAINT departments_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.doctor_schedules
    ADD CONSTRAINT doctor_schedules_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.doctor_services
    ADD CONSTRAINT doctor_services_pkey PRIMARY KEY (doctor_id, service_id);

ALTER TABLE ONLY public.doctors
    ADD CONSTRAINT doctors_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.faqs
    ADD CONSTRAINT faqs_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.insurance_providers
    ADD CONSTRAINT insurance_providers_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.patients
    ADD CONSTRAINT patients_personal_id_key UNIQUE (personal_id);

ALTER TABLE ONLY public.patients
    ADD CONSTRAINT patients_pkey PRIMARY KEY (id);

ALTER TABLE ONLY public.services
    ADD CONSTRAINT services_code_key UNIQUE (code);

ALTER TABLE ONLY public.services
    ADD CONSTRAINT services_pkey PRIMARY KEY (id);

CREATE INDEX idx_appointments_doctor_time ON public.appointments USING btree (doctor_id, starts_at);

CREATE INDEX idx_appointments_patient ON public.appointments USING btree (patient_id);

CREATE INDEX idx_doctors_department ON public.doctors USING btree (department_id);

CREATE INDEX idx_schedules_doctor ON public.doctor_schedules USING btree (doctor_id, day_of_week);

CREATE INDEX idx_services_department ON public.services USING btree (department_id);

CREATE UNIQUE INDEX uq_doctor_slot ON public.appointments USING btree (doctor_id, starts_at) WHERE (status = ANY (ARRAY['დაჯავშნილი'::text, 'დადასტურებული'::text]));

ALTER TABLE ONLY public.appointments
    ADD CONSTRAINT appointments_doctor_id_fkey FOREIGN KEY (doctor_id) REFERENCES public.doctors(id);

ALTER TABLE ONLY public.appointments
    ADD CONSTRAINT appointments_patient_id_fkey FOREIGN KEY (patient_id) REFERENCES public.patients(id);

ALTER TABLE ONLY public.appointments
    ADD CONSTRAINT appointments_service_id_fkey FOREIGN KEY (service_id) REFERENCES public.services(id);

ALTER TABLE ONLY public.doctor_schedules
    ADD CONSTRAINT doctor_schedules_doctor_id_fkey FOREIGN KEY (doctor_id) REFERENCES public.doctors(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.doctor_services
    ADD CONSTRAINT doctor_services_doctor_id_fkey FOREIGN KEY (doctor_id) REFERENCES public.doctors(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.doctor_services
    ADD CONSTRAINT doctor_services_service_id_fkey FOREIGN KEY (service_id) REFERENCES public.services(id) ON DELETE CASCADE;

ALTER TABLE ONLY public.doctors
    ADD CONSTRAINT doctors_department_id_fkey FOREIGN KEY (department_id) REFERENCES public.departments(id);

ALTER TABLE ONLY public.patients
    ADD CONSTRAINT patients_insurance_provider_id_fkey FOREIGN KEY (insurance_provider_id) REFERENCES public.insurance_providers(id);

ALTER TABLE ONLY public.services
    ADD CONSTRAINT services_department_id_fkey FOREIGN KEY (department_id) REFERENCES public.departments(id);
