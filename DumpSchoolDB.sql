--
-- PostgreSQL database dump
--

-- Dumped from database version 17.2
-- Dumped by pg_dump version 17.2

-- Started on 2025-04-28 18:08:42

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 4 (class 2615 OID 2200)
-- Name: public; Type: SCHEMA; Schema: -; Owner: pg_database_owner
--

CREATE SCHEMA public;


ALTER SCHEMA public OWNER TO pg_database_owner;

--
-- TOC entry 4966 (class 0 OID 0)
-- Dependencies: 4
-- Name: SCHEMA public; Type: COMMENT; Schema: -; Owner: pg_database_owner
--

COMMENT ON SCHEMA public IS 'standard public schema';


SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 222 (class 1259 OID 93798)
-- Name: classes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.classes (
    id bigint NOT NULL,
    name text NOT NULL,
    class_year integer NOT NULL
);


ALTER TABLE public.classes OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 93797)
-- Name: classes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.classes ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.classes_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 233 (class 1259 OID 93890)
-- Name: exam_marks; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.exam_marks (
    id bigint NOT NULL,
    exam bigint NOT NULL,
    mark smallint NOT NULL,
    student bigint NOT NULL
);


ALTER TABLE public.exam_marks OWNER TO postgres;

--
-- TOC entry 235 (class 1259 OID 93934)
-- Name: exam_marks_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.exam_marks ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.exam_marks_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 228 (class 1259 OID 93828)
-- Name: exams; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.exams (
    id bigint NOT NULL,
    subject bigint NOT NULL,
    name text
);


ALTER TABLE public.exams OWNER TO postgres;

--
-- TOC entry 232 (class 1259 OID 93885)
-- Name: exams_classes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.exams_classes (
    id bigint NOT NULL,
    exam bigint NOT NULL,
    class_id bigint NOT NULL,
    date date NOT NULL
);


ALTER TABLE public.exams_classes OWNER TO postgres;

--
-- TOC entry 236 (class 1259 OID 93935)
-- Name: exams_classes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.exams_classes ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.exams_classes_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 227 (class 1259 OID 93827)
-- Name: exams_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.exams ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.exams_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 217 (class 1259 OID 93744)
-- Name: subjects; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.subjects (
    id bigint NOT NULL,
    name text NOT NULL
);


ALTER TABLE public.subjects OWNER TO postgres;

--
-- TOC entry 226 (class 1259 OID 93814)
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    id bigint NOT NULL,
    name text NOT NULL,
    role bigint DEFAULT 5 NOT NULL,
    tg_id bigint NOT NULL,
    pass_hash bigint,
    linked_tg boolean DEFAULT false NOT NULL,
    login text NOT NULL
);


ALTER TABLE public.users OWNER TO postgres;

--
-- TOC entry 245 (class 1259 OID 94142)
-- Name: full_exam_marks; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.full_exam_marks AS
 SELECT exams.id AS e_id,
    exams.name,
    classes.id AS class_id,
    classes.name AS class_name,
    exams_classes.date AS exam_date,
    students.id AS student_id,
    students.tg_id AS student_tg_id,
    students.name AS student_name,
    exam_marks.mark,
    subjects.id AS subjects_id,
    subjects.name AS subjects_name
   FROM (((((public.exam_marks
     JOIN public.users students ON ((exam_marks.student = students.id)))
     JOIN public.exams_classes ON ((exams_classes.exam = exam_marks.exam)))
     JOIN public.classes ON ((exams_classes.exam = classes.id)))
     JOIN public.exams ON ((exam_marks.exam = exams.id)))
     JOIN public.subjects ON ((exams.subject = subjects.id)));


ALTER VIEW public.full_exam_marks OWNER TO postgres;

--
-- TOC entry 231 (class 1259 OID 93867)
-- Name: schedule; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.schedule (
    id bigint NOT NULL,
    date date NOT NULL,
    "time" time without time zone NOT NULL,
    subject bigint NOT NULL,
    plan bigint,
    class bigint NOT NULL,
    teacher bigint NOT NULL
);


ALTER TABLE public.schedule OWNER TO postgres;

--
-- TOC entry 218 (class 1259 OID 93770)
-- Name: study_plan; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.study_plan (
    id bigint NOT NULL,
    date daterange NOT NULL,
    name text NOT NULL
);


ALTER TABLE public.study_plan OWNER TO postgres;

--
-- TOC entry 246 (class 1259 OID 94153)
-- Name: full_schedule; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.full_schedule AS
 SELECT schedule.id AS sc_id,
    schedule.date AS sc_date,
    schedule."time" AS sc_time,
    schedule.subject AS sc_subject_id,
    subjects.name AS sc_subject,
    schedule.plan AS sc_plan_id,
    study_plan.date AS sc_plan,
    schedule.class AS sc_class_id,
    classes.name AS sc_class,
    schedule.teacher AS sc_teacher_id,
    users.tg_id AS sc_teacher_tg,
    users.name
   FROM ((((public.schedule
     JOIN public.subjects ON ((schedule.subject = subjects.id)))
     JOIN public.study_plan ON ((study_plan.id = schedule.plan)))
     JOIN public.classes ON ((schedule.class = classes.id)))
     JOIN public.users ON ((schedule.teacher = users.id)));


ALTER VIEW public.full_schedule OWNER TO postgres;

--
-- TOC entry 230 (class 1259 OID 93844)
-- Name: subject_marks; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.subject_marks (
    id bigint NOT NULL,
    student bigint NOT NULL,
    mark bigint NOT NULL,
    schedule bigint NOT NULL
);


ALTER TABLE public.subject_marks OWNER TO postgres;

--
-- TOC entry 243 (class 1259 OID 94113)
-- Name: full_subject_marks; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.full_subject_marks AS
 SELECT subject_marks.id AS sm_id,
    subject_marks.student,
    students.tg_id AS student_tg_id,
    students.name AS student_name,
    subject_marks.mark,
    schedule.date,
    schedule."time",
    subjects.id AS s_id,
    subjects.name,
    schedule.teacher,
    teachers.tg_id AS teachers_tg_id,
    teachers.name AS teacher_name
   FROM ((((public.subject_marks
     JOIN public.users students ON ((subject_marks.student = students.id)))
     JOIN public.schedule ON ((subject_marks.schedule = schedule.id)))
     JOIN public.users teachers ON ((schedule.teacher = teachers.id)))
     JOIN public.subjects ON ((schedule.subject = subjects.id)));


ALTER VIEW public.full_subject_marks OWNER TO postgres;

--
-- TOC entry 239 (class 1259 OID 93992)
-- Name: students_classes; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.students_classes (
    id bigint NOT NULL,
    class_id bigint NOT NULL,
    student bigint NOT NULL
);


ALTER TABLE public.students_classes OWNER TO postgres;

--
-- TOC entry 244 (class 1259 OID 94135)
-- Name: future_exams; Type: VIEW; Schema: public; Owner: postgres
--

CREATE VIEW public.future_exams AS
 SELECT exams.id AS e_id,
    exams.name,
    classes.id AS class_id,
    classes.name AS class_name,
    exams_classes.date AS exam_date,
    students.id AS student_id,
    students.tg_id AS student_tg_id,
    students.name AS student_name,
    subjects.id AS subject_id,
    subjects.name AS subject_name
   FROM (((((public.exams
     JOIN public.exams_classes ON ((exams_classes.exam = exams.id)))
     JOIN public.classes ON ((exams_classes.exam = classes.id)))
     JOIN public.students_classes ON ((students_classes.class_id = classes.id)))
     JOIN public.users students ON ((students_classes.student = students.id)))
     JOIN public.subjects ON ((exams.subject = subjects.id)))
  WHERE (exams_classes.date >= CURRENT_DATE);


ALTER VIEW public.future_exams OWNER TO postgres;

--
-- TOC entry 229 (class 1259 OID 93843)
-- Name: marks_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.subject_marks ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.marks_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 250 (class 1259 OID 94170)
-- Name: paided; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.paided (
    id bigint NOT NULL,
    payment bigint NOT NULL,
    amount bigint NOT NULL,
    date date DEFAULT CURRENT_DATE NOT NULL
);


ALTER TABLE public.paided OWNER TO postgres;

--
-- TOC entry 249 (class 1259 OID 94169)
-- Name: paided_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.paided ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.paided_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 248 (class 1259 OID 94159)
-- Name: payments; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.payments (
    id bigint NOT NULL,
    class_id bigint NOT NULL,
    payment_per_student bigint NOT NULL,
    "desc" text
);


ALTER TABLE public.payments OWNER TO postgres;

--
-- TOC entry 247 (class 1259 OID 94158)
-- Name: payments_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.payments ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.payments_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 219 (class 1259 OID 93777)
-- Name: plan_subjects; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.plan_subjects (
    id bigint NOT NULL,
    plan bigint NOT NULL,
    subject bigint NOT NULL,
    quantity bigint NOT NULL
);


ALTER TABLE public.plan_subjects OWNER TO postgres;

--
-- TOC entry 234 (class 1259 OID 93910)
-- Name: plan_subjects_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.plan_subjects ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.plan_subjects_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 224 (class 1259 OID 93806)
-- Name: roles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.roles (
    id bigint NOT NULL,
    name text NOT NULL,
    permissions text NOT NULL
);


ALTER TABLE public.roles OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 93805)
-- Name: roles_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.roles ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.roles_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 242 (class 1259 OID 94051)
-- Name: schedule_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.schedule ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.schedule_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 238 (class 1259 OID 93971)
-- Name: sessions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.sessions (
    id bigint NOT NULL,
    "user" bigint NOT NULL,
    tg_id bigint NOT NULL,
    expired timestamp without time zone DEFAULT (CURRENT_TIMESTAMP + ('01:00:00'::interval * (24)::double precision)) NOT NULL
);


ALTER TABLE public.sessions OWNER TO postgres;

--
-- TOC entry 237 (class 1259 OID 93970)
-- Name: sessions_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.sessions ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.sessions_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 240 (class 1259 OID 93995)
-- Name: students_classes_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.students_classes ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.students_classes_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 241 (class 1259 OID 94039)
-- Name: study_plan_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.study_plan ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.study_plan_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 220 (class 1259 OID 93796)
-- Name: subjects_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.subjects ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.subjects_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 225 (class 1259 OID 93813)
-- Name: users_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public.users ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.users_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 4936 (class 0 OID 93798)
-- Dependencies: 222
-- Data for Name: classes; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.classes OVERRIDING SYSTEM VALUE VALUES (1, '11А', 11);
INSERT INTO public.classes OVERRIDING SYSTEM VALUE VALUES (2, '11Б', 11);


--
-- TOC entry 4947 (class 0 OID 93890)
-- Dependencies: 233
-- Data for Name: exam_marks; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.exam_marks OVERRIDING SYSTEM VALUE VALUES (1, 1, 5, 1);


--
-- TOC entry 4942 (class 0 OID 93828)
-- Dependencies: 228
-- Data for Name: exams; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.exams OVERRIDING SYSTEM VALUE VALUES (1, 1, 'Срез знаний по математике');
INSERT INTO public.exams OVERRIDING SYSTEM VALUE VALUES (2, 1, 'Контрольная (тригонометрия)');
INSERT INTO public.exams OVERRIDING SYSTEM VALUE VALUES (3, 2, 'Контрольная по русскому');


--
-- TOC entry 4946 (class 0 OID 93885)
-- Dependencies: 232
-- Data for Name: exams_classes; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.exams_classes OVERRIDING SYSTEM VALUE VALUES (1, 1, 1, '2025-04-30');
INSERT INTO public.exams_classes OVERRIDING SYSTEM VALUE VALUES (2, 1, 2, '2025-05-15');
INSERT INTO public.exams_classes OVERRIDING SYSTEM VALUE VALUES (3, 2, 2, '2025-05-05');


--
-- TOC entry 4960 (class 0 OID 94170)
-- Dependencies: 250
-- Data for Name: paided; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.paided OVERRIDING SYSTEM VALUE VALUES (1, 10, 333, '2025-04-25');
INSERT INTO public.paided OVERRIDING SYSTEM VALUE VALUES (2, 13, 22, '2025-04-25');
INSERT INTO public.paided OVERRIDING SYSTEM VALUE VALUES (3, 20, 500, '2025-04-27');


--
-- TOC entry 4958 (class 0 OID 94159)
-- Dependencies: 248
-- Data for Name: payments; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (1, 1, 500, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (2, 1, 500, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (3, 1, 666, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (4, 1, 500, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (5, 1, 666, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (6, 1, 666, 'еуые');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (7, 1, 666, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (8, 1, 222, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (9, 2, 333, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (10, 1, 333, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (11, 1, 205, 'Проверка');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (12, 1, 1, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (13, 1, 22, 'test');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (14, 2, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (15, 1, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (16, 2, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (17, 1, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (18, 2, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (19, 1, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (20, 1, 500, 'На оплату школьных обедов');
INSERT INTO public.payments OVERRIDING SYSTEM VALUE VALUES (21, 2, 666, 'На оплату школьных обедов');


--
-- TOC entry 4933 (class 0 OID 93777)
-- Dependencies: 219
-- Data for Name: plan_subjects; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.plan_subjects OVERRIDING SYSTEM VALUE VALUES (1, 1, 1, 200);
INSERT INTO public.plan_subjects OVERRIDING SYSTEM VALUE VALUES (2, 1, 2, 150);
INSERT INTO public.plan_subjects OVERRIDING SYSTEM VALUE VALUES (3, 3, 1, 15);
INSERT INTO public.plan_subjects OVERRIDING SYSTEM VALUE VALUES (4, 3, 2, 10);


--
-- TOC entry 4938 (class 0 OID 93806)
-- Dependencies: 224
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.roles OVERRIDING SYSTEM VALUE VALUES (1, 'Супер-пользователь', '{
    "student": "True",
    "teacher": "True",
    "admin": "True"
}');
INSERT INTO public.roles OVERRIDING SYSTEM VALUE VALUES (2, 'Администратор', '{
    "student": "False",
    "teacher": "False",
    "admin": "True"
}');
INSERT INTO public.roles OVERRIDING SYSTEM VALUE VALUES (3, 'Директор', '{
    "student": "False",
    "teacher": "True",
    "admin": "False"
}');
INSERT INTO public.roles OVERRIDING SYSTEM VALUE VALUES (4, 'Завуч', '{
    "student": "False",
    "teacher": "True",
    "admin": "False"
}');
INSERT INTO public.roles OVERRIDING SYSTEM VALUE VALUES (5, 'Ученик', '{
    "student": "True",
    "teacher": "False",
    "admin": "False"
}');


--
-- TOC entry 4945 (class 0 OID 93867)
-- Dependencies: 231
-- Data for Name: schedule; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (1, '2025-04-23', '12:00:00', 1, 1, 1, 3);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (2, '2025-05-15', '08:00:00', 1, 1, 1, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (625, '2025-05-01', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (626, '2025-05-02', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (627, '2025-05-03', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (628, '2025-05-04', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (629, '2025-05-05', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (630, '2025-05-06', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (631, '2025-05-07', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (632, '2025-05-08', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (633, '2025-05-09', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (634, '2025-05-10', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (635, '2025-05-11', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (636, '2025-05-12', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (637, '2025-05-13', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (638, '2025-05-14', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (639, '2025-05-15', '08:00:00', 1, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (640, '2025-05-01', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (641, '2025-05-02', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (642, '2025-05-03', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (643, '2025-05-04', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (644, '2025-05-05', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (645, '2025-05-06', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (646, '2025-05-07', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (647, '2025-05-08', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (648, '2025-05-09', '09:00:00', 2, 3, 2, 1);
INSERT INTO public.schedule OVERRIDING SYSTEM VALUE VALUES (649, '2025-05-10', '09:00:00', 2, 3, 2, 1);


--
-- TOC entry 4952 (class 0 OID 93971)
-- Dependencies: 238
-- Data for Name: sessions; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (4, 4, 908104694, '2025-04-24 19:28:19.628796');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (5, 8, 908104694, '2025-04-24 19:28:47.505684');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (1, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (2, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (3, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (6, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (7, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (8, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (9, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (10, 1, 908104694, '2025-04-27 19:03:57.504046');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (11, 3, 908104694, '2025-04-27 19:09:50.358299');
INSERT INTO public.sessions OVERRIDING SYSTEM VALUE VALUES (12, 1, 908104694, '2025-04-28 20:10:02.137821');


--
-- TOC entry 4953 (class 0 OID 93992)
-- Dependencies: 239
-- Data for Name: students_classes; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.students_classes OVERRIDING SYSTEM VALUE VALUES (2, 1, 1);
INSERT INTO public.students_classes OVERRIDING SYSTEM VALUE VALUES (3, 1, 3);


--
-- TOC entry 4932 (class 0 OID 93770)
-- Dependencies: 218
-- Data for Name: study_plan; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.study_plan OVERRIDING SYSTEM VALUE VALUES (1, '[2025-01-01,2026-01-01)', 'План на 2025 год');
INSERT INTO public.study_plan OVERRIDING SYSTEM VALUE VALUES (3, '[2025-05-01,2025-06-01)', 'План на май 2025');
INSERT INTO public.study_plan OVERRIDING SYSTEM VALUE VALUES (4, '[2025-04-01,2025-05-01)', 'План на апрель 2025');


--
-- TOC entry 4944 (class 0 OID 93844)
-- Dependencies: 230
-- Data for Name: subject_marks; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.subject_marks OVERRIDING SYSTEM VALUE VALUES (1, 1, 5, 1);
INSERT INTO public.subject_marks OVERRIDING SYSTEM VALUE VALUES (3, 1, 5, 1);


--
-- TOC entry 4931 (class 0 OID 93744)
-- Dependencies: 217
-- Data for Name: subjects; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.subjects OVERRIDING SYSTEM VALUE VALUES (1, 'Математика');
INSERT INTO public.subjects OVERRIDING SYSTEM VALUE VALUES (2, 'Русский язык');


--
-- TOC entry 4940 (class 0 OID 93814)
-- Dependencies: 226
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

INSERT INTO public.users OVERRIDING SYSTEM VALUE VALUES (1, 'admin', 1, 908104694, 2609342884, true, 'admin');
INSERT INTO public.users OVERRIDING SYSTEM VALUE VALUES (3, 'test_user', 5, -1, 2609342884, false, 'test_user');
INSERT INTO public.users OVERRIDING SYSTEM VALUE VALUES (4, 'Максим', 5, -2, 2609342884, true, 'student1');
INSERT INTO public.users OVERRIDING SYSTEM VALUE VALUES (8, 'Женя', 5, -3, 2609342884, false, 'stud2');


--
-- TOC entry 4967 (class 0 OID 0)
-- Dependencies: 221
-- Name: classes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.classes_id_seq', 2, true);


--
-- TOC entry 4968 (class 0 OID 0)
-- Dependencies: 235
-- Name: exam_marks_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.exam_marks_id_seq', 1, true);


--
-- TOC entry 4969 (class 0 OID 0)
-- Dependencies: 236
-- Name: exams_classes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.exams_classes_id_seq', 3, true);


--
-- TOC entry 4970 (class 0 OID 0)
-- Dependencies: 227
-- Name: exams_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.exams_id_seq', 3, true);


--
-- TOC entry 4971 (class 0 OID 0)
-- Dependencies: 229
-- Name: marks_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.marks_id_seq', 3, true);


--
-- TOC entry 4972 (class 0 OID 0)
-- Dependencies: 249
-- Name: paided_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.paided_id_seq', 3, true);


--
-- TOC entry 4973 (class 0 OID 0)
-- Dependencies: 247
-- Name: payments_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.payments_id_seq', 21, true);


--
-- TOC entry 4974 (class 0 OID 0)
-- Dependencies: 234
-- Name: plan_subjects_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.plan_subjects_id_seq', 4, true);


--
-- TOC entry 4975 (class 0 OID 0)
-- Dependencies: 223
-- Name: roles_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.roles_id_seq', 5, true);


--
-- TOC entry 4976 (class 0 OID 0)
-- Dependencies: 242
-- Name: schedule_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.schedule_id_seq', 649, true);


--
-- TOC entry 4977 (class 0 OID 0)
-- Dependencies: 237
-- Name: sessions_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.sessions_id_seq', 12, true);


--
-- TOC entry 4978 (class 0 OID 0)
-- Dependencies: 240
-- Name: students_classes_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.students_classes_id_seq', 3, true);


--
-- TOC entry 4979 (class 0 OID 0)
-- Dependencies: 241
-- Name: study_plan_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.study_plan_id_seq', 4, true);


--
-- TOC entry 4980 (class 0 OID 0)
-- Dependencies: 220
-- Name: subjects_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.subjects_id_seq', 2, true);


--
-- TOC entry 4981 (class 0 OID 0)
-- Dependencies: 225
-- Name: users_id_seq; Type: SEQUENCE SET; Schema: public; Owner: postgres
--

SELECT pg_catalog.setval('public.users_id_seq', 8, true);


--
-- TOC entry 4738 (class 2606 OID 93804)
-- Name: classes classes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.classes
    ADD CONSTRAINT classes_pkey PRIMARY KEY (id);


--
-- TOC entry 4754 (class 2606 OID 93894)
-- Name: exam_marks exam_marks_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exam_marks
    ADD CONSTRAINT exam_marks_pkey PRIMARY KEY (id);


--
-- TOC entry 4752 (class 2606 OID 93889)
-- Name: exams_classes exams_classes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exams_classes
    ADD CONSTRAINT exams_classes_pkey PRIMARY KEY (id);


--
-- TOC entry 4746 (class 2606 OID 93832)
-- Name: exams exams_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exams
    ADD CONSTRAINT exams_pkey PRIMARY KEY (id);


--
-- TOC entry 4748 (class 2606 OID 93848)
-- Name: subject_marks marks_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.subject_marks
    ADD CONSTRAINT marks_pkey PRIMARY KEY (id);


--
-- TOC entry 4762 (class 2606 OID 94175)
-- Name: paided paided_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.paided
    ADD CONSTRAINT paided_pkey PRIMARY KEY (id);


--
-- TOC entry 4760 (class 2606 OID 94163)
-- Name: payments payments_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT payments_pkey PRIMARY KEY (id);


--
-- TOC entry 4736 (class 2606 OID 93917)
-- Name: plan_subjects plan_subjects_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.plan_subjects
    ADD CONSTRAINT plan_subjects_pkey PRIMARY KEY (id);


--
-- TOC entry 4740 (class 2606 OID 93812)
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (id);


--
-- TOC entry 4750 (class 2606 OID 94056)
-- Name: schedule schedule_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.schedule
    ADD CONSTRAINT schedule_pkey PRIMARY KEY (id);


--
-- TOC entry 4756 (class 2606 OID 93975)
-- Name: sessions sessions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sessions
    ADD CONSTRAINT sessions_pkey PRIMARY KEY (id);


--
-- TOC entry 4758 (class 2606 OID 94000)
-- Name: students_classes students_classes_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.students_classes
    ADD CONSTRAINT students_classes_pkey PRIMARY KEY (id);


--
-- TOC entry 4734 (class 2606 OID 94046)
-- Name: study_plan study_plan_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.study_plan
    ADD CONSTRAINT study_plan_pkey PRIMARY KEY (id);


--
-- TOC entry 4732 (class 2606 OID 93750)
-- Name: subjects subjects_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.subjects
    ADD CONSTRAINT subjects_pkey PRIMARY KEY (id);


--
-- TOC entry 4742 (class 2606 OID 93969)
-- Name: users users_login_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_login_key UNIQUE NULLS NOT DISTINCT (login);


--
-- TOC entry 4744 (class 2606 OID 93820)
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (id);


--
-- TOC entry 4775 (class 2606 OID 93895)
-- Name: exam_marks exam_marks_exam_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exam_marks
    ADD CONSTRAINT exam_marks_exam_fkey FOREIGN KEY (exam) REFERENCES public.exams(id);


--
-- TOC entry 4776 (class 2606 OID 93900)
-- Name: exam_marks exam_marks_student_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exam_marks
    ADD CONSTRAINT exam_marks_student_fkey FOREIGN KEY (student) REFERENCES public.users(id);


--
-- TOC entry 4773 (class 2606 OID 93953)
-- Name: exams_classes exams_classes_class_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exams_classes
    ADD CONSTRAINT exams_classes_class_fkey FOREIGN KEY (class_id) REFERENCES public.classes(id) NOT VALID;


--
-- TOC entry 4774 (class 2606 OID 93905)
-- Name: exams_classes exams_classes_exam_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exams_classes
    ADD CONSTRAINT exams_classes_exam_fkey FOREIGN KEY (exam) REFERENCES public.exams(id) NOT VALID;


--
-- TOC entry 4766 (class 2606 OID 93838)
-- Name: exams exams_subject_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.exams
    ADD CONSTRAINT exams_subject_fkey FOREIGN KEY (subject) REFERENCES public.subjects(id);


--
-- TOC entry 4767 (class 2606 OID 93849)
-- Name: subject_marks marks_student_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.subject_marks
    ADD CONSTRAINT marks_student_fkey FOREIGN KEY (student) REFERENCES public.users(id);


--
-- TOC entry 4781 (class 2606 OID 94176)
-- Name: paided paided_payment_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.paided
    ADD CONSTRAINT paided_payment_fkey FOREIGN KEY (payment) REFERENCES public.payments(id);


--
-- TOC entry 4780 (class 2606 OID 94164)
-- Name: payments payments_class_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.payments
    ADD CONSTRAINT payments_class_fkey FOREIGN KEY (class_id) REFERENCES public.classes(id);


--
-- TOC entry 4763 (class 2606 OID 94088)
-- Name: plan_subjects plan_subjects_plan_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.plan_subjects
    ADD CONSTRAINT plan_subjects_plan_fkey FOREIGN KEY (plan) REFERENCES public.study_plan(id) NOT VALID;


--
-- TOC entry 4764 (class 2606 OID 94093)
-- Name: plan_subjects plan_subjects_plan_fkey1; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.plan_subjects
    ADD CONSTRAINT plan_subjects_plan_fkey1 FOREIGN KEY (plan) REFERENCES public.study_plan(id) NOT VALID;


--
-- TOC entry 4769 (class 2606 OID 94067)
-- Name: schedule schedule_class_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.schedule
    ADD CONSTRAINT schedule_class_fkey FOREIGN KEY (class) REFERENCES public.classes(id) NOT VALID;


--
-- TOC entry 4770 (class 2606 OID 94062)
-- Name: schedule schedule_plan_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.schedule
    ADD CONSTRAINT schedule_plan_fkey FOREIGN KEY (plan) REFERENCES public.study_plan(id) NOT VALID;


--
-- TOC entry 4771 (class 2606 OID 94057)
-- Name: schedule schedule_subject_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.schedule
    ADD CONSTRAINT schedule_subject_fkey FOREIGN KEY (subject) REFERENCES public.subjects(id) NOT VALID;


--
-- TOC entry 4772 (class 2606 OID 94072)
-- Name: schedule schedule_teacher_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.schedule
    ADD CONSTRAINT schedule_teacher_fkey FOREIGN KEY (teacher) REFERENCES public.users(id) NOT VALID;


--
-- TOC entry 4777 (class 2606 OID 93976)
-- Name: sessions sessions_user_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.sessions
    ADD CONSTRAINT sessions_user_fkey FOREIGN KEY ("user") REFERENCES public.users(id);


--
-- TOC entry 4778 (class 2606 OID 94001)
-- Name: students_classes students_classes_class_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.students_classes
    ADD CONSTRAINT students_classes_class_fkey FOREIGN KEY (class_id) REFERENCES public.classes(id) NOT VALID;


--
-- TOC entry 4779 (class 2606 OID 94006)
-- Name: students_classes students_classes_student_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.students_classes
    ADD CONSTRAINT students_classes_student_fkey FOREIGN KEY (student) REFERENCES public.users(id) NOT VALID;


--
-- TOC entry 4768 (class 2606 OID 94083)
-- Name: subject_marks subject_marks_schedule_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.subject_marks
    ADD CONSTRAINT subject_marks_schedule_fkey FOREIGN KEY (schedule) REFERENCES public.schedule(id) NOT VALID;


--
-- TOC entry 4765 (class 2606 OID 93928)
-- Name: users users_role_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_role_fkey FOREIGN KEY (role) REFERENCES public.roles(id) NOT VALID;


-- Completed on 2025-04-28 18:08:42

--
-- PostgreSQL database dump complete
--

