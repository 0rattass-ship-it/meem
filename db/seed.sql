-- Invented regression fixtures only; never apply this file to a live database.

INSERT INTO auth.users (id,instance_id,aud,role,email,encrypted_password,email_confirmed_at,created_at,updated_at,confirmation_token,recovery_token,email_change,email_change_token_new,raw_app_meta_data,raw_user_meta_data)
VALUES ('00000000-0000-4000-8000-00000000e201','00000000-0000-0000-0000-000000000000','authenticated','authenticated','cd8b9d985d98ad98420d8a7d8aed8aad8a8d8a7d8b120d985d8aad8acd8b1@customers.local',extensions.crypt('DemoStoreTest2026!',extensions.gen_salt('bf')),now(),now()+interval '1 day',now(),'','','','','{"provider":"email","providers":["email"]}','{"name":"عميل اختبار متجر"}') ON CONFLICT (id) DO NOTHING;
INSERT INTO auth.identities (id,user_id,provider,provider_id,identity_data,created_at,updated_at)
VALUES (gen_random_uuid(),'00000000-0000-4000-8000-00000000e201','email','00000000-0000-4000-8000-00000000e201','{"sub":"00000000-0000-4000-8000-00000000e201","email":"cd8b9d985d98ad98420d8a7d8aed8aad8a8d8a7d8b120d985d8aad8acd8b1@customers.local"}',now(),now()) ON CONFLICT (provider_id,provider) DO NOTHING;
INSERT INTO public.orders (id,order_number,customer_name,total,status,payment_method,user_id,delivery_time)
VALUES ('00000000-0000-4000-8000-00000000f001',910001,'عميل اختبار متجر',25,'new','pay_at_store','00000000-0000-4000-8000-00000000e201','12:00') ON CONFLICT (id) DO NOTHING;

INSERT INTO auth.users (id,instance_id,aud,role,email,encrypted_password,email_confirmed_at,created_at,updated_at,confirmation_token,recovery_token,email_change,email_change_token_new,raw_app_meta_data,raw_user_meta_data)
VALUES ('00000000-0000-4000-8000-00000000e202','00000000-0000-0000-0000-000000000000','authenticated','authenticated','cd8b9d985d98ad98420d8a7d8aed8aad8a8d8a7d8b120d8a2d8aed8b1@customers.local',extensions.crypt('DemoStoreTest2026!',extensions.gen_salt('bf')),now(),now()+interval '1 day',now(),'','','','','{"provider":"email","providers":["email"]}','{"name":"عميل اختبار آخر"}') ON CONFLICT (id) DO NOTHING;
INSERT INTO auth.identities (id,user_id,provider,provider_id,identity_data,created_at,updated_at)
VALUES (gen_random_uuid(),'00000000-0000-4000-8000-00000000e202','email','00000000-0000-4000-8000-00000000e202','{"sub":"00000000-0000-4000-8000-00000000e202","email":"cd8b9d985d98ad98420d8a7d8aed8aad8a8d8a7d8b120d8a2d8aed8b1@customers.local"}',now(),now()) ON CONFLICT (provider_id,provider) DO NOTHING;
INSERT INTO public.orders (id,order_number,customer_name,total,status,payment_method,user_id,delivery_time)
VALUES ('00000000-0000-4000-8000-00000000f002',910002,'عميل اختبار آخر',25,'new','pay_at_store','00000000-0000-4000-8000-00000000e202','12:00') ON CONFLICT (id) DO NOTHING;

INSERT INTO public.categories (id,name,sort_order) VALUES ('00000000-0000-4000-8000-00000000e210','أمثلة الاختبار',100) ON CONFLICT (id) DO NOTHING;
INSERT INTO public.products (id,category_id,name,price,is_available) VALUES ('00000000-0000-4000-8000-00000000e211','00000000-0000-4000-8000-00000000e210','ساندويتش اختبار',25,true) ON CONFLICT (id) DO NOTHING;
