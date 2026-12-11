--
-- PostgreSQL database dump
--

\restrict bv4BvLuyR1yKlJicamO1gdSnZnte5DZsKDSwKlTzvgQGLAJ6wdog0tKNrguRvlG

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
-- Name: bai_viet; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.bai_viet (
    bai_viet_id integer NOT NULL,
    tai_khoan_id integer NOT NULL,
    chuyen_muc_id integer NOT NULL,
    tieu_de character varying(200) NOT NULL,
    noi_dung text NOT NULL,
    ngay_dang timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL
);


--
-- Name: bai_viet_bai_viet_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.bai_viet ALTER COLUMN bai_viet_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.bai_viet_bai_viet_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: binh_luan; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.binh_luan (
    binh_luan_id integer NOT NULL,
    bai_viet_id integer NOT NULL,
    tai_khoan_id integer NOT NULL,
    binh_luan_cha_id integer,
    noi_dung text NOT NULL,
    ngay_tao timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT binh_luan_check CHECK (((binh_luan_cha_id IS NULL) OR (binh_luan_cha_id <> binh_luan_id)))
);


--
-- Name: binh_luan_binh_luan_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.binh_luan ALTER COLUMN binh_luan_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.binh_luan_binh_luan_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: chuyen_muc; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.chuyen_muc (
    chuyen_muc_id integer NOT NULL,
    ten_chuyen_muc character varying(150) NOT NULL,
    mo_ta text,
    nguoi_tao_id integer NOT NULL,
    trang_thai character varying(20) DEFAULT 'cho_duyet'::character varying NOT NULL,
    ngay_tao timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT chuyen_muc_trang_thai_check CHECK (((trang_thai)::text = ANY ((ARRAY['cho_duyet'::character varying, 'hoat_dong'::character varying, 'tu_choi'::character varying])::text[])))
);


--
-- Name: chuyen_muc_chuyen_muc_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.chuyen_muc ALTER COLUMN chuyen_muc_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.chuyen_muc_chuyen_muc_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: ma_xac_thuc_email; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.ma_xac_thuc_email (
    otp_id integer NOT NULL,
    tai_khoan_id integer NOT NULL,
    otp_hash text NOT NULL,
    het_han_luc timestamp without time zone NOT NULL,
    so_lan_nhap_sai integer DEFAULT 0 NOT NULL,
    ngay_tao timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT ma_xac_thuc_email_so_lan_nhap_sai_check CHECK (((so_lan_nhap_sai >= 0) AND (so_lan_nhap_sai <= 5)))
);


--
-- Name: ma_xac_thuc_email_otp_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.ma_xac_thuc_email ALTER COLUMN otp_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.ma_xac_thuc_email_otp_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: tai_khoan; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tai_khoan (
    tai_khoan_id integer NOT NULL,
    ma_dinh_danh character varying(30) NOT NULL,
    ho_ten character varying(150) NOT NULL,
    vai_tro character varying(20) NOT NULL,
    email character varying(150),
    mat_khau_hash text,
    trang_thai character varying(20) DEFAULT 'chua_dang_ky'::character varying NOT NULL,
    ngay_tao timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT tai_khoan_check CHECK ((((trang_thai)::text = 'chua_dang_ky'::text) OR (((trang_thai)::text = ANY ((ARRAY['cho_xac_thuc'::character varying, 'da_xac_thuc'::character varying])::text[])) AND (email IS NOT NULL)) OR (((trang_thai)::text = ANY ((ARRAY['hoat_dong'::character varying, 'khoa'::character varying])::text[])) AND (email IS NOT NULL) AND (mat_khau_hash IS NOT NULL)))),
    CONSTRAINT tai_khoan_email_check CHECK (((email IS NULL) OR ((email)::text ~* '^[A-Za-z0-9._%+-]+@gmail\.com$'::text))),
    CONSTRAINT tai_khoan_trang_thai_check CHECK (((trang_thai)::text = ANY ((ARRAY['chua_dang_ky'::character varying, 'cho_xac_thuc'::character varying, 'da_xac_thuc'::character varying, 'hoat_dong'::character varying, 'khoa'::character varying])::text[]))),
    CONSTRAINT tai_khoan_vai_tro_check CHECK (((vai_tro)::text = ANY ((ARRAY['hoc_sinh'::character varying, 'giao_vien'::character varying, 'quan_tri'::character varying])::text[])))
);


--
-- Name: tai_khoan_tai_khoan_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.tai_khoan ALTER COLUMN tai_khoan_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.tai_khoan_tai_khoan_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: tin_nhan; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tin_nhan (
    tin_nhan_id integer NOT NULL,
    nguoi_gui_id integer NOT NULL,
    nguoi_nhan_id integer NOT NULL,
    noi_dung text NOT NULL,
    thoi_gian_gui timestamp without time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    da_doc boolean DEFAULT false NOT NULL,
    CONSTRAINT tin_nhan_check CHECK ((nguoi_gui_id <> nguoi_nhan_id))
);


--
-- Name: tin_nhan_tin_nhan_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.tin_nhan ALTER COLUMN tin_nhan_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.tin_nhan_tin_nhan_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: tu_khoa_cam; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.tu_khoa_cam (
    tu_khoa_id integer NOT NULL,
    tu_khoa character varying(100) NOT NULL,
    kich_hoat boolean DEFAULT true NOT NULL,
    nguoi_tao_id integer NOT NULL
);


--
-- Name: tu_khoa_cam_tu_khoa_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

ALTER TABLE public.tu_khoa_cam ALTER COLUMN tu_khoa_id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public.tu_khoa_cam_tu_khoa_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- Name: bai_viet bai_viet_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bai_viet
    ADD CONSTRAINT bai_viet_pkey PRIMARY KEY (bai_viet_id);


--
-- Name: binh_luan binh_luan_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.binh_luan
    ADD CONSTRAINT binh_luan_pkey PRIMARY KEY (binh_luan_id);


--
-- Name: chuyen_muc chuyen_muc_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chuyen_muc
    ADD CONSTRAINT chuyen_muc_pkey PRIMARY KEY (chuyen_muc_id);


--
-- Name: chuyen_muc chuyen_muc_ten_chuyen_muc_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chuyen_muc
    ADD CONSTRAINT chuyen_muc_ten_chuyen_muc_key UNIQUE (ten_chuyen_muc);


--
-- Name: ma_xac_thuc_email ma_xac_thuc_email_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ma_xac_thuc_email
    ADD CONSTRAINT ma_xac_thuc_email_pkey PRIMARY KEY (otp_id);


--
-- Name: ma_xac_thuc_email ma_xac_thuc_email_tai_khoan_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ma_xac_thuc_email
    ADD CONSTRAINT ma_xac_thuc_email_tai_khoan_id_key UNIQUE (tai_khoan_id);


--
-- Name: tai_khoan tai_khoan_email_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tai_khoan
    ADD CONSTRAINT tai_khoan_email_key UNIQUE (email);


--
-- Name: tai_khoan tai_khoan_ma_dinh_danh_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tai_khoan
    ADD CONSTRAINT tai_khoan_ma_dinh_danh_key UNIQUE (ma_dinh_danh);


--
-- Name: tai_khoan tai_khoan_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tai_khoan
    ADD CONSTRAINT tai_khoan_pkey PRIMARY KEY (tai_khoan_id);


--
-- Name: tin_nhan tin_nhan_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tin_nhan
    ADD CONSTRAINT tin_nhan_pkey PRIMARY KEY (tin_nhan_id);


--
-- Name: tu_khoa_cam tu_khoa_cam_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tu_khoa_cam
    ADD CONSTRAINT tu_khoa_cam_pkey PRIMARY KEY (tu_khoa_id);


--
-- Name: tu_khoa_cam tu_khoa_cam_tu_khoa_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tu_khoa_cam
    ADD CONSTRAINT tu_khoa_cam_tu_khoa_key UNIQUE (tu_khoa);


--
-- Name: idx_bai_viet_chuyen_muc; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_bai_viet_chuyen_muc ON public.bai_viet USING btree (chuyen_muc_id, ngay_dang DESC);


--
-- Name: idx_binh_luan_bai_viet; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_binh_luan_bai_viet ON public.binh_luan USING btree (bai_viet_id, ngay_tao);


--
-- Name: idx_binh_luan_cha; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_binh_luan_cha ON public.binh_luan USING btree (binh_luan_cha_id);


--
-- Name: idx_tin_nhan_gui_nhan; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_tin_nhan_gui_nhan ON public.tin_nhan USING btree (nguoi_gui_id, nguoi_nhan_id, thoi_gian_gui);


--
-- Name: bai_viet bai_viet_chuyen_muc_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bai_viet
    ADD CONSTRAINT bai_viet_chuyen_muc_id_fkey FOREIGN KEY (chuyen_muc_id) REFERENCES public.chuyen_muc(chuyen_muc_id);


--
-- Name: bai_viet bai_viet_tai_khoan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.bai_viet
    ADD CONSTRAINT bai_viet_tai_khoan_id_fkey FOREIGN KEY (tai_khoan_id) REFERENCES public.tai_khoan(tai_khoan_id);


--
-- Name: binh_luan binh_luan_bai_viet_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.binh_luan
    ADD CONSTRAINT binh_luan_bai_viet_id_fkey FOREIGN KEY (bai_viet_id) REFERENCES public.bai_viet(bai_viet_id);


--
-- Name: binh_luan binh_luan_binh_luan_cha_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.binh_luan
    ADD CONSTRAINT binh_luan_binh_luan_cha_id_fkey FOREIGN KEY (binh_luan_cha_id) REFERENCES public.binh_luan(binh_luan_id);


--
-- Name: binh_luan binh_luan_tai_khoan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.binh_luan
    ADD CONSTRAINT binh_luan_tai_khoan_id_fkey FOREIGN KEY (tai_khoan_id) REFERENCES public.tai_khoan(tai_khoan_id);


--
-- Name: chuyen_muc chuyen_muc_nguoi_tao_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.chuyen_muc
    ADD CONSTRAINT chuyen_muc_nguoi_tao_id_fkey FOREIGN KEY (nguoi_tao_id) REFERENCES public.tai_khoan(tai_khoan_id);


--
-- Name: ma_xac_thuc_email ma_xac_thuc_email_tai_khoan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.ma_xac_thuc_email
    ADD CONSTRAINT ma_xac_thuc_email_tai_khoan_id_fkey FOREIGN KEY (tai_khoan_id) REFERENCES public.tai_khoan(tai_khoan_id) ON DELETE CASCADE;


--
-- Name: tin_nhan tin_nhan_nguoi_gui_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tin_nhan
    ADD CONSTRAINT tin_nhan_nguoi_gui_id_fkey FOREIGN KEY (nguoi_gui_id) REFERENCES public.tai_khoan(tai_khoan_id);


--
-- Name: tin_nhan tin_nhan_nguoi_nhan_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tin_nhan
    ADD CONSTRAINT tin_nhan_nguoi_nhan_id_fkey FOREIGN KEY (nguoi_nhan_id) REFERENCES public.tai_khoan(tai_khoan_id);


--
-- Name: tu_khoa_cam tu_khoa_cam_nguoi_tao_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.tu_khoa_cam
    ADD CONSTRAINT tu_khoa_cam_nguoi_tao_id_fkey FOREIGN KEY (nguoi_tao_id) REFERENCES public.tai_khoan(tai_khoan_id);


--
-- PostgreSQL database dump complete
--

\unrestrict bv4BvLuyR1yKlJicamO1gdSnZnte5DZsKDSwKlTzvgQGLAJ6wdog0tKNrguRvlG

