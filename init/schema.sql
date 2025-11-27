--
-- PostgreSQL database dump
--

-- Dumped from database version 15.15
-- Dumped by pg_dump version 15.15

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: atencion; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.atencion (
    atencion_id integer NOT NULL,
    documento_id bigint NOT NULL,
    entidad_salud character varying(255) NOT NULL,
    fecha_ingreso timestamp without time zone NOT NULL,
    modalidad_entrega character varying(50) NOT NULL,
    entorno_atencion character varying(50) NOT NULL,
    via_ingreso character varying(50),
    causa_atencion text,
    fecha_triage timestamp without time zone,
    clasificacion_triage character varying(10),
    atencion_fhir_id character varying
);


ALTER TABLE public.atencion OWNER TO postgres;

--
-- Name: atencion_atencion_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.atencion_atencion_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.atencion_atencion_id_seq OWNER TO postgres;

--
-- Name: atencion_atencion_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.atencion_atencion_id_seq OWNED BY public.atencion.atencion_id;


--
-- Name: diagnostico; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.diagnostico (
    diagnostico_id integer NOT NULL,
    atencion_id integer NOT NULL,
    tipo_diagnostico_ingreso character varying(50),
    diagnostico_ingreso character varying(255) NOT NULL,
    tipo_diagnostico_egreso character varying(50),
    diagnostico_egreso character varying(255),
    diagnostico_rel1 character varying(255),
    diagnostico_rel2 character varying(255),
    diagnostico_rel3 character varying(255),
    condition_fhir_id character varying
);


ALTER TABLE public.diagnostico OWNER TO postgres;

--
-- Name: diagnostico_diagnostico_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.diagnostico_diagnostico_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.diagnostico_diagnostico_id_seq OWNER TO postgres;

--
-- Name: diagnostico_diagnostico_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.diagnostico_diagnostico_id_seq OWNED BY public.diagnostico.diagnostico_id;


--
-- Name: egreso; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.egreso (
    egreso_id integer NOT NULL,
    atencion_id integer NOT NULL,
    fecha_salida timestamp without time zone NOT NULL,
    condicion_salida character varying(100) NOT NULL,
    diagnostico_muerte character varying(255),
    codigo_prestador character varying(20),
    tipo_incapacidad character varying(100),
    dias_incapacidad integer,
    dias_lic_maternidad integer,
    alergias text,
    antecedente_familiar text,
    riesgos_ocupacionales text,
    responsable_egreso character varying(255)
);


ALTER TABLE public.egreso OWNER TO postgres;

--
-- Name: egreso_egreso_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.egreso_egreso_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.egreso_egreso_id_seq OWNER TO postgres;

--
-- Name: egreso_egreso_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.egreso_egreso_id_seq OWNED BY public.egreso.egreso_id;


--
-- Name: observacion; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.observacion (
    observacion_id character varying(36) NOT NULL,
    atencion_id integer NOT NULL,
    codigo character varying(50) NOT NULL,
    descripcion character varying(255),
    categoria character varying(50),
    fecha_observacion timestamp with time zone NOT NULL,
    valor_numero numeric(10,2),
    unidad character varying(20),
    sistema_unidad character varying(200),
    codigo_unidad character varying(50),
    observation_fhir_id character varying,
    componente_raw text
);


ALTER TABLE public.observacion OWNER TO postgres;

--
-- Name: profesional_salud; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.profesional_salud (
    id_personal_salud character varying(36) NOT NULL,
    nombre character varying(255) NOT NULL,
    especialidad character varying(100) NOT NULL
);


ALTER TABLE public.profesional_salud OWNER TO postgres;

--
-- Name: tecnologia_salud; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.tecnologia_salud (
    tecnologia_id character varying(36) NOT NULL,
    atencion_id integer NOT NULL,
    descripcion_medicamento character varying(255) NOT NULL,
    dosis integer,
    via_administracion character varying(50),
    frecuencia character varying(50),
    dias_tratamiento integer,
    unidad character varying,
    id_personal_salud character varying(36),
    finalidad_tecnologia character varying(255),
    medication_administration_fhir_id character varying
);


ALTER TABLE public.tecnologia_salud OWNER TO postgres;

--
-- Name: usuario; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.usuario (
    documento_id bigint NOT NULL,
    pais_nacionalidad character varying(100) NOT NULL,
    nombre_completo character varying(255) NOT NULL,
    fecha_nacimiento date NOT NULL,
    edad integer,
    sexo character varying(10) NOT NULL,
    genero character varying(20),
    ocupacion character varying(100),
    voluntad_anticipada boolean,
    categoria_discapacidad character varying(50),
    pais_residencia character varying(100),
    municipio_residencia character varying(100),
    etnia character varying(50),
    comunidad_etnica character varying(100),
    zona_residencia character varying(50),
    paciente_fhir_id character varying
);


ALTER TABLE public.usuario OWNER TO postgres;

--
-- Name: usuario_documento_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

CREATE SEQUENCE public.usuario_documento_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


ALTER TABLE public.usuario_documento_id_seq OWNER TO postgres;

--
-- Name: usuario_documento_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: postgres
--

ALTER SEQUENCE public.usuario_documento_id_seq OWNED BY public.usuario.documento_id;


--
-- Name: atencion atencion_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.atencion ALTER COLUMN atencion_id SET DEFAULT nextval('public.atencion_atencion_id_seq'::regclass);


--
-- Name: diagnostico diagnostico_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.diagnostico ALTER COLUMN diagnostico_id SET DEFAULT nextval('public.diagnostico_diagnostico_id_seq'::regclass);


--
-- Name: egreso egreso_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.egreso ALTER COLUMN egreso_id SET DEFAULT nextval('public.egreso_egreso_id_seq'::regclass);


--
-- Name: usuario documento_id; Type: DEFAULT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuario ALTER COLUMN documento_id SET DEFAULT nextval('public.usuario_documento_id_seq'::regclass);

--
-- Name: atencion_atencion_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.atencion_atencion_id_seq', 1, true);


--
-- Name: diagnostico_diagnostico_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.diagnostico_diagnostico_id_seq', 1, true);


--
-- Name: egreso_egreso_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.egreso_egreso_id_seq', 1, false);


--
-- Name: usuario_documento_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.usuario_documento_id_seq', 1, false);


--
-- Name: atencion atencion_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.atencion
    ADD CONSTRAINT atencion_pkey PRIMARY KEY (atencion_id);


--
-- Name: diagnostico diagnostico_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.diagnostico
    ADD CONSTRAINT diagnostico_pkey PRIMARY KEY (diagnostico_id);


--
-- Name: egreso egreso_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.egreso
    ADD CONSTRAINT egreso_pkey PRIMARY KEY (egreso_id);


--
-- Name: observacion observacion_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.observacion
    ADD CONSTRAINT observacion_pkey PRIMARY KEY (observacion_id);


--
-- Name: profesional_salud profesional_salud_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.profesional_salud
    ADD CONSTRAINT profesional_salud_pkey PRIMARY KEY (id_personal_salud);


--
-- Name: tecnologia_salud tecnologia_salud_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tecnologia_salud
    ADD CONSTRAINT tecnologia_salud_pkey PRIMARY KEY (tecnologia_id);


--
-- Name: usuario usuario_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.usuario
    ADD CONSTRAINT usuario_pkey PRIMARY KEY (documento_id);


--
-- Name: atencion atencion_documento_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.atencion
    ADD CONSTRAINT atencion_documento_id_fkey FOREIGN KEY (documento_id) REFERENCES public.usuario(documento_id);


--
-- Name: diagnostico diagnostico_atencion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.diagnostico
    ADD CONSTRAINT diagnostico_atencion_id_fkey FOREIGN KEY (atencion_id) REFERENCES public.atencion(atencion_id);


--
-- Name: egreso egreso_atencion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.egreso
    ADD CONSTRAINT egreso_atencion_id_fkey FOREIGN KEY (atencion_id) REFERENCES public.atencion(atencion_id);


--
-- Name: observacion observacion_atencion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.observacion
    ADD CONSTRAINT observacion_atencion_id_fkey FOREIGN KEY (atencion_id) REFERENCES public.atencion(atencion_id);


--
-- Name: tecnologia_salud tecnologia_salud_atencion_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tecnologia_salud
    ADD CONSTRAINT tecnologia_salud_atencion_id_fkey FOREIGN KEY (atencion_id) REFERENCES public.atencion(atencion_id);


--
-- Name: tecnologia_salud tecnologia_salud_id_personal_salud_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.tecnologia_salud
    ADD CONSTRAINT tecnologia_salud_id_personal_salud_fkey FOREIGN KEY (id_personal_salud) REFERENCES public.profesional_salud(id_personal_salud);


--
-- PostgreSQL database dump complete
--


