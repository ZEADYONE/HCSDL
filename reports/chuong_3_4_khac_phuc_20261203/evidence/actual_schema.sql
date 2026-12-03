--
-- PostgreSQL database dump
--

\restrict kBi6p4Vq6NlvEgbaVjEiOgWVVbIBk2ngOLH8Ndl4dvoKWBEuvctqyaBpYKlzP7D

-- Dumped from database version 18.6
-- Dumped by pg_dump version 18.6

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

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: image_features; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.image_features (
    id integer NOT NULL,
    image_id integer NOT NULL,
    color_vector real[] NOT NULL,
    texture_vector real[] NOT NULL,
    shape_vector real[] NOT NULL,
    feature_version character varying(32) NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL,
    CONSTRAINT ck_color_vector_dimensions CHECK (((array_ndims(color_vector) = 1) AND (cardinality(color_vector) = 504))),
    CONSTRAINT ck_shape_vector_dimensions CHECK (((array_ndims(shape_vector) = 1) AND (cardinality(shape_vector) = 2987))),
    CONSTRAINT ck_texture_vector_dimensions CHECK (((array_ndims(texture_vector) = 1) AND (cardinality(texture_vector) = 46)))
);


--
-- Name: image_features_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.image_features_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: image_features_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.image_features_id_seq OWNED BY public.image_features.id;


--
-- Name: images; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.images (
    id integer NOT NULL,
    file_name character varying(512) NOT NULL,
    file_path character varying(2048) NOT NULL,
    processed_path character varying(2048) NOT NULL,
    species character varying(255),
    width integer NOT NULL,
    height integer NOT NULL,
    created_at timestamp with time zone DEFAULT now() NOT NULL
);


--
-- Name: images_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.images_id_seq
    AS integer
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: images_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.images_id_seq OWNED BY public.images.id;


--
-- Name: image_features id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.image_features ALTER COLUMN id SET DEFAULT nextval('public.image_features_id_seq'::regclass);


--
-- Name: images id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.images ALTER COLUMN id SET DEFAULT nextval('public.images_id_seq'::regclass);


--
-- Name: image_features image_features_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.image_features
    ADD CONSTRAINT image_features_pkey PRIMARY KEY (id);


--
-- Name: images images_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.images
    ADD CONSTRAINT images_pkey PRIMARY KEY (id);


--
-- Name: ix_image_features_feature_version; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_image_features_feature_version ON public.image_features USING btree (feature_version);


--
-- Name: ix_image_features_image_id; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_image_features_image_id ON public.image_features USING btree (image_id);


--
-- Name: ix_images_file_path; Type: INDEX; Schema: public; Owner: -
--

CREATE UNIQUE INDEX ix_images_file_path ON public.images USING btree (file_path);


--
-- Name: ix_images_species; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX ix_images_species ON public.images USING btree (species);


--
-- Name: image_features image_features_image_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.image_features
    ADD CONSTRAINT image_features_image_id_fkey FOREIGN KEY (image_id) REFERENCES public.images(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict kBi6p4Vq6NlvEgbaVjEiOgWVVbIBk2ngOLH8Ndl4dvoKWBEuvctqyaBpYKlzP7D

