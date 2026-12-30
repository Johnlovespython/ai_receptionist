-- Fictional clinic catalogue. Contains no patients or appointments.

INSERT INTO public.clinic_info (id, name, address, phone, email, website, opening_hours, emergency_note, parking) VALUES (1, 'კლინიკა „ჯანმრთელი ცხოვრება“', 'თბილისი, ჭავჭავაძის გამზ. 45', '+995 32 200 00 00', 'info@healthylife.example', 'https://healthylife.example', 'ორშაბათი–პარასკევი 09:00–20:00, შაბათი 10:00–16:00, კვირა დაკეტილია', 'სასწრაფო შემთხვევაში დარეკეთ 112-ზე. კლინიკა არ არის გადაუდებელი დახმარების ცენტრი.', 'უფასო პარკინგი შენობის უკან, 20 ადგილი.');

INSERT INTO public.clinic_policies (id, code, title, content) VALUES (1, 'CANCEL', 'გაუქმების წესი', 'ვიზიტის გაუქმება უფასოა 24 საათით ადრე. გვიან გაუქმების ან გამოუცხადებლობის შემთხვევაში შემდეგ ჯავშანს შეიძლება დაემატოს 20 ლარი.');
INSERT INTO public.clinic_policies (id, code, title, content) VALUES (2, 'LATE', 'დაგვიანება', '15 წუთზე მეტი დაგვიანების შემთხვევაში ვიზიტი შეიძლება გადაიტანონ.');
INSERT INTO public.clinic_policies (id, code, title, content) VALUES (3, 'PRIVACY', 'კონფიდენციალურობა', 'პაციენტის მონაცემები დაცულია და მესამე პირს არ გადაეცემა თანხმობის გარეშე.');
INSERT INTO public.clinic_policies (id, code, title, content) VALUES (4, 'MINORS', 'არასრულწლოვნები', '18 წლამდე პაციენტს უნდა ახლდეს მშობელი ან კანონიერი წარმომადგენელი.');
INSERT INTO public.clinic_policies (id, code, title, content) VALUES (5, 'AI', 'AI რეცეპციონისტი', 'AI რეცეპციონისტი არ სვამს დიაგნოზს და არ ნიშნავს მკურნალობას. სამედიცინო კითხვებზე გთხოვთ მიმართოთ ექიმს.');

INSERT INTO public.departments (id, code, name, description, floor) VALUES (1, 'GEN', 'ზოგადი პრაქტიკა', 'პირველადი კონსულტაცია, ჩეკაპი, რეფერალი.', 1);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (2, 'CARD', 'კარდიოლოგია', 'გულ-სისხლძარღვთა დაავადებების დიაგნოსტიკა და მკურნალობა.', 2);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (3, 'PED', 'პედიატრია', 'ბავშვთა ჯანმრთელობა 0-დან 18 წლამდე, აცრები.', 1);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (4, 'DERM', 'დერმატოლოგია', 'კანის, თმის და ფრჩხილის დაავადებები.', 3);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (5, 'GYN', 'გინეკოლოგია', 'ქალთა ჯანმრთელობა, ორსულობის მართვა.', 3);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (6, 'ENT', 'ოტორინოლარინგოლოგია', 'ყური, ყელი, ცხვირი.', 2);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (7, 'NEUR', 'ნევროლოგია', 'თავის ტკივილი, ნერვული სისტემის დაავადებები.', 2);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (8, 'LAB', 'ლაბორატორია', 'სისხლის და შარდის ანალიზები.', 0);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (9, 'RAD', 'რადიოლოგია', 'ექოსკოპია, რენტგენი.', 0);
INSERT INTO public.departments (id, code, name, description, floor) VALUES (10, 'DENT', 'სტომატოლოგია', 'კბილის მკურნალობა და ჰიგიენა.', 4);

INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (1, 1, 'ნინო', 'ბერიძე', 'მედიცინის დოქტორი', 'ოჯახის ექიმი', 12, '{ქართული,ინგლისური,რუსული}', 'ნინო 12 წელია ოჯახის ექიმად მუშაობს, სპეციალიზდება პრევენციულ მედიცინაზე.', 50.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (2, 1, 'გიორგი', 'კაპანაძე', 'მედიცინის დოქტორი', 'თერაპევტი', 8, '{ქართული,ინგლისური}', 'გიორგი მართავს ქრონიკულ დაავადებებს: დიაბეტი, ჰიპერტენზია.', 50.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (3, 2, 'დავით', 'ლომიძე', 'პროფესორი', 'კარდიოლოგი', 20, '{ქართული,ინგლისური,რუსული}', 'დავითი გამოცდილი კარდიოლოგია, ატარებს ექოკარდიოგრაფიას და სტრეს-ტესტს.', 90.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (4, 2, 'თამარ', 'გელაშვილი', 'მედიცინის დოქტორი', 'კარდიოლოგი', 9, '{ქართული,რუსული}', 'თამარი სპეციალიზდება არითმიებზე და ჰოლტერ მონიტორინგზე.', 80.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (5, 3, 'ანა', 'მაისურაძე', 'მედიცინის დოქტორი', 'პედიატრი', 15, '{ქართული,ინგლისური}', 'ანა ბავშვებს 0-დან 18 წლამდე უწევს კონსულტაციას და ატარებს აცრებს.', 60.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (6, 4, 'ლევან', 'ჩიქოვანი', 'მედიცინის დოქტორი', 'დერმატოლოგი', 11, '{ქართული,ინგლისური,რუსული}', 'ლევანი მუშაობს აკნეზე, ეგზემაზე და ხალების შემოწმებაზე.', 70.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (7, 5, 'მარიამ', 'წიკლაური', 'მედიცინის დოქტორი', 'გინეკოლოგი', 14, '{ქართული,რუსული}', 'მარიამი მართავს ორსულობას და ატარებს გინეკოლოგიურ ექოსკოპიას.', 70.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (8, 6, 'ირაკლი', 'ხარაძე', 'მედიცინის დოქტორი', 'ოტორინოლარინგოლოგი', 10, '{ქართული,ინგლისური}', 'ირაკლი მკურნალობს სინუსიტს, ოტიტს და ტონზილიტს.', 60.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (9, 7, 'ეკა', 'ჯაფარიძე', 'მედიცინის დოქტორი', 'ნევროლოგი', 13, '{ქართული,ინგლისური,რუსული}', 'ეკა სპეციალიზდება შაკიკსა და ძილის დარღვევებზე.', 80.00, true);
INSERT INTO public.doctors (id, department_id, first_name, last_name, title, specialty, years_experience, languages, bio, consultation_fee, is_active) VALUES (10, 10, 'საბა', 'ნოზაძე', 'სტომატოლოგი', 'სტომატოლოგი', 7, '{ქართული,ინგლისური}', 'საბა ატარებს კბილის მკურნალობას, წმენდას და გათეთრებას.', 40.00, true);

INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (1, 1, 1, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (2, 3, 1, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (3, 5, 1, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (4, 7, 1, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (5, 9, 1, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (6, 1, 2, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (7, 3, 2, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (8, 5, 2, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (9, 7, 2, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (10, 9, 2, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (11, 1, 3, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (12, 3, 3, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (13, 5, 3, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (14, 7, 3, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (15, 9, 3, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (16, 1, 4, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (17, 3, 4, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (18, 5, 4, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (19, 7, 4, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (20, 9, 4, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (21, 1, 5, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (22, 3, 5, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (23, 5, 5, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (24, 7, 5, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (25, 9, 5, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (26, 2, 1, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (27, 4, 1, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (28, 6, 1, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (29, 8, 1, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (30, 10, 1, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (31, 2, 2, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (32, 4, 2, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (33, 6, 2, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (34, 8, 2, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (35, 10, 2, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (36, 2, 3, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (37, 4, 3, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (38, 6, 3, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (39, 8, 3, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (40, 10, 3, '14:00:00', '20:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (41, 2, 4, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (42, 4, 4, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (43, 6, 4, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (44, 8, 4, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (45, 10, 4, '09:00:00', '14:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (46, 2, 6, '10:00:00', '16:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (47, 4, 6, '10:00:00', '16:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (48, 6, 6, '10:00:00', '16:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (49, 8, 6, '10:00:00', '16:00:00', 30);
INSERT INTO public.doctor_schedules (id, doctor_id, day_of_week, start_time, end_time, slot_minutes) VALUES (50, 10, 6, '10:00:00', '16:00:00', 30);

INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (1, 1, 'GEN-CONS', 'ოჯახის ექიმის კონსულტაცია', 'ზოგადი გასინჯვა და საჭიროების შემთხვევაში რეფერალი.', NULL, 30, 50.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (2, 1, 'GEN-CHECK', 'სრული ჩეკაპი', 'კონსულტაცია, სისხლის საერთო ანალიზი, შაქარი, ქოლესტერინი, ეკგ.', 'მოდით უზმოდ, ბოლო საკვები 8–12 საათით ადრე.', 90, 180.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (3, 2, 'CARD-CONS', 'კარდიოლოგის კონსულტაცია', 'გასინჯვა, წნევის გაზომვა, რეკომენდაციები.', 'მოიტანეთ წინა კვლევები.', 30, 90.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (4, 2, 'CARD-ECG', 'ელექტროკარდიოგრამა (ეკგ)', 'გულის ელექტრული აქტივობის ჩაწერა.', NULL, 15, 30.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (5, 2, 'CARD-ECHO', 'ექოკარდიოგრაფია', 'გულის ულტრაბგერითი კვლევა.', NULL, 30, 120.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (6, 2, 'CARD-HOLTER', 'ჰოლტერ მონიტორინგი (24 საათი)', '24-საათიანი ეკგ ჩაწერა პორტატული აპარატით.', 'მოდით შხაპის მიღების შემდეგ, აპარატს 24 საათი ატარებთ.', 20, 150.00, 'ლარი', true, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (7, 3, 'PED-CONS', 'პედიატრის კონსულტაცია', 'ბავშვის გასინჯვა და განვითარების შეფასება.', 'მოიტანეთ აცრების ბარათი.', 30, 60.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (8, 3, 'PED-VACC', 'ვაქცინაცია', 'ეროვნული კალენდრით გათვალისწინებული აცრები.', 'ბავშვი უნდა იყოს ჯანმრთელი, სიცხის გარეშე.', 15, 20.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (9, 4, 'DERM-CONS', 'დერმატოლოგის კონსულტაცია', 'კანის გასინჯვა და მკურნალობის გეგმა.', NULL, 30, 70.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (10, 4, 'DERM-DERMO', 'დერმატოსკოპია (ხალების შემოწმება)', 'ხალების შემოწმება დერმატოსკოპით.', NULL, 30, 80.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (11, 5, 'GYN-CONS', 'გინეკოლოგის კონსულტაცია', 'გინეკოლოგიური გასინჯვა.', NULL, 30, 70.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (12, 5, 'GYN-US', 'გინეკოლოგიური ექოსკოპია', 'მცირე მენჯის ულტრაბგერითი კვლევა.', 'საჭიროა სავსე შარდის ბუშტი.', 30, 80.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (13, 6, 'ENT-CONS', 'ლორ ექიმის კონსულტაცია', 'ყურის, ყელის და ცხვირის გასინჯვა.', NULL, 30, 60.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (14, 7, 'NEUR-CONS', 'ნევროლოგის კონსულტაცია', 'ნევროლოგიური გასინჯვა.', 'მოიტანეთ MRI ან CT კვლევა, თუ გაქვთ.', 40, 80.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (15, 8, 'LAB-CBC', 'სისხლის საერთო ანალიზი', 'სისხლის ძირითადი მაჩვენებლები.', 'სასურველია უზმოდ.', 10, 15.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (16, 8, 'LAB-GLU', 'გლუკოზა', 'სისხლში შაქრის დონე.', 'უზმოდ, 8 საათი საკვების გარეშე.', 10, 8.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (17, 8, 'LAB-LIPID', 'ლიპიდური პროფილი', 'ქოლესტერინი და ტრიგლიცერიდები.', 'უზმოდ, 12 საათი საკვების გარეშე.', 10, 35.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (18, 8, 'LAB-TSH', 'ფარისებრი ჯირკვლის ჰორმონი (TSH)', 'ფარისებრი ჯირკვლის ფუნქციის შემოწმება.', NULL, 10, 25.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (19, 9, 'RAD-ABD', 'მუცლის ღრუს ექოსკოპია', 'ღვიძლის, ნაღვლის ბუშტის, თირკმლების კვლევა.', 'უზმოდ, 6 საათი საკვების გარეშე.', 30, 70.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (20, 9, 'RAD-XRAY', 'გულმკერდის რენტგენი', 'ფილტვების რენტგენოგრაფია.', 'მოიხსენით ლითონის სამკაულები.', 15, 40.00, 'ლარი', true, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (21, 10, 'DENT-CLEAN', 'კბილების პროფესიული წმენდა', 'ნადების და ქვის მოცილება.', NULL, 45, 80.00, 'ლარი', false, true);
INSERT INTO public.services (id, department_id, code, name, description, preparation, duration_minutes, price, currency, requires_referral, is_active) VALUES (22, 10, 'DENT-FILL', 'კბილის დაბჟენა', 'კარიესის მკურნალობა და ბჟენი.', NULL, 60, 100.00, 'ლარი', false, true);

INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (2, 1);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (1, 1);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (2, 2);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (1, 2);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (4, 3);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (3, 3);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (4, 4);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (3, 4);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (4, 5);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (3, 5);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (4, 6);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (3, 6);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (5, 7);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (5, 8);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (6, 9);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (6, 10);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (7, 11);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (7, 12);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (8, 13);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (9, 14);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (10, 21);
INSERT INTO public.doctor_services (doctor_id, service_id) VALUES (10, 22);

INSERT INTO public.faqs (id, category, question, answer) VALUES (1, 'ჯავშანი', 'როგორ ჩავეწერო ექიმთან?', 'შეგიძლიათ ჩაეწეროთ ჩვენს AI რეცეპციონისტთან ჩატით, დარეკოთ +995 32 200 00 00 ან მობრძანდეთ კლინიკაში.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (2, 'ჯავშანი', 'შემიძლია ვიზიტის გადატანა?', 'დიახ, ვიზიტის გადატანა ან გაუქმება უფასოა ვიზიტამდე 24 საათით ადრე.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (3, 'გადახდა', 'გადახდის რა მეთოდები გაქვთ?', 'ვიღებთ ნაღდ ფულს, საბანკო ბარათებს და Apple Pay / Google Pay-ს.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (4, 'დაზღვევა', 'რომელ სადაზღვევოებთან თანამშრომლობთ?', 'ვთანამშრომლობთ ჯი პი აი ჰოლდინგთან, ალდაგთან, არდისთან, იმედი L-თან და საყოველთაო ჯანდაცვის პროგრამასთან.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (5, 'პასუხები', 'როდის იქნება ანალიზის პასუხი მზად?', 'სისხლის საერთო ანალიზი მზადაა იმავე დღეს, ჰორმონები 1–2 სამუშაო დღეში. პასუხს მიიღებთ ელფოსტით ან SMS-ით.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (6, 'ვიზიტი', 'რა უნდა მოვიტანო პირველ ვიზიტზე?', 'პირადობის მოწმობა, სადაზღვევო ბარათი თუ გაქვთ, და წინა კვლევების შედეგები.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (7, 'ვიზიტი', 'ბავშვთან ერთად შემიძლია მოსვლა?', 'დიახ, გვაქვს პედიატრია და ბავშვთა მოსაცდელი ოთახი.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (8, 'ენა', 'რა ენებზე საუბრობენ ექიმები?', 'ექიმების უმეტესობა საუბრობს ქართულად, ინგლისურად და რუსულად.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (9, 'სასწრაფო', 'გაქვთ სასწრაფო დახმარება?', 'არა, ჩვენ არ ვართ გადაუდებელი დახმარების ცენტრი. სასწრაფო შემთხვევაში დარეკეთ 112-ზე.');
INSERT INTO public.faqs (id, category, question, answer) VALUES (10, 'რეფერალი', 'მჭირდება რეფერალი სპეციალისტთან?', 'უმეტეს სპეციალისტთან რეფერალი არ გჭირდებათ. ჰოლტერი და რენტგენი საჭიროებს ექიმის მიმართვას.');

INSERT INTO public.insurance_providers (id, name, coverage_note, is_active) VALUES (1, 'ჯი პი აი ჰოლდინგი', 'ფარავს კონსულტაციებს 70%-ით, ლაბორატორიას 80%-ით.', true);
INSERT INTO public.insurance_providers (id, name, coverage_note, is_active) VALUES (2, 'ალდაგი', 'ფარავს კონსულტაციებს 80%-ით პოლისის მიხედვით.', true);
INSERT INTO public.insurance_providers (id, name, coverage_note, is_active) VALUES (3, 'არდი', 'ფარავს კონსულტაციებს და ექოსკოპიას 60%-ით.', true);
INSERT INTO public.insurance_providers (id, name, coverage_note, is_active) VALUES (4, 'იმედი L', 'ფარავს ლაბორატორიულ კვლევებს 100%-ით.', true);
INSERT INTO public.insurance_providers (id, name, coverage_note, is_active) VALUES (5, 'საყოველთაო ჯანდაცვის პროგრამა', 'სახელმწიფო პროგრამა ფარავს ოჯახის ექიმს და ძირითად ანალიზებს.', true);

SELECT pg_catalog.setval('public.clinic_info_id_seq', 1, true);

SELECT pg_catalog.setval('public.clinic_policies_id_seq', 5, true);

SELECT pg_catalog.setval('public.departments_id_seq', 10, true);

SELECT pg_catalog.setval('public.doctor_schedules_id_seq', 50, true);

SELECT pg_catalog.setval('public.doctors_id_seq', 10, true);

SELECT pg_catalog.setval('public.faqs_id_seq', 10, true);

SELECT pg_catalog.setval('public.insurance_providers_id_seq', 5, true);

SELECT pg_catalog.setval('public.services_id_seq', 22, true);
