
PRAGMA foreign_keys = ON;

CREATE TABLE roles (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);

CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, role_id INTEGER NOT NULL, full_name TEXT NOT NULL, login TEXT NOT NULL UNIQUE, password TEXT NOT NULL, FOREIGN KEY (role_id) REFERENCES roles(id));

CREATE TABLE categories (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);

CREATE TABLE suppliers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);

CREATE TABLE manufacturers (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);

CREATE TABLE products (article TEXT PRIMARY KEY, name TEXT NOT NULL, unit TEXT NOT NULL, price REAL NOT NULL CHECK (price >= 0), supplier_id INTEGER NOT NULL, manufacturer_id INTEGER NOT NULL, category_id INTEGER NOT NULL, discount INTEGER NOT NULL DEFAULT 0 CHECK (discount BETWEEN 0 AND 100), stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0), description TEXT, photo_path TEXT, FOREIGN KEY (supplier_id) REFERENCES suppliers(id), FOREIGN KEY (manufacturer_id) REFERENCES manufacturers(id), FOREIGN KEY (category_id) REFERENCES categories(id));

CREATE TABLE pickup_points (id INTEGER PRIMARY KEY AUTOINCREMENT, address TEXT NOT NULL UNIQUE);

CREATE TABLE order_statuses (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE);

CREATE TABLE orders (id INTEGER PRIMARY KEY, order_date TEXT, delivery_date TEXT, pickup_point_id INTEGER NOT NULL, customer_id INTEGER, receive_code INTEGER NOT NULL, status_id INTEGER NOT NULL, FOREIGN KEY (pickup_point_id) REFERENCES pickup_points(id), FOREIGN KEY (customer_id) REFERENCES users(id), FOREIGN KEY (status_id) REFERENCES order_statuses(id));

CREATE TABLE order_items (id INTEGER PRIMARY KEY AUTOINCREMENT, order_id INTEGER NOT NULL, product_article TEXT NOT NULL, quantity INTEGER NOT NULL CHECK (quantity > 0), FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE, FOREIGN KEY (product_article) REFERENCES products(article));


-- Data imported from source Excel files
INSERT INTO "categories" VALUES(1,'Игровой набор');
INSERT INTO "categories" VALUES(2,'Конструктор');
INSERT INTO "categories" VALUES(3,'Детский музыкальный инструмент');
INSERT INTO "categories" VALUES(4,'Машинка');
INSERT INTO "manufacturers" VALUES(1,'ABSпластик');
INSERT INTO "manufacturers" VALUES(3,'BambiniFelici');
INSERT INTO "manufacturers" VALUES(6,'Junion');
INSERT INTO "order_items" VALUES(1,1,'PMEZMH',2);
INSERT INTO "order_items" VALUES(2,1,'BPV4MM',2);
INSERT INTO "order_items" VALUES(3,2,'JVL42J',1);
INSERT INTO "order_items" VALUES(4,2,'F895RB',1);
INSERT INTO "order_items" VALUES(5,3,'3XBOTN',10);
INSERT INTO "order_items" VALUES(6,3,'3L7RCZ',10);
INSERT INTO "order_items" VALUES(7,4,'S72AM3',5);
INSERT INTO "order_items" VALUES(8,4,'2G3280',4);
INSERT INTO "order_items" VALUES(9,5,'MIO8YV',2);
INSERT INTO "order_items" VALUES(10,5,'UER2QD',2);
INSERT INTO "order_items" VALUES(11,6,'PMEZMH',2);
INSERT INTO "order_items" VALUES(12,6,'BPV4MM',2);
INSERT INTO "order_items" VALUES(13,7,'JVL42J',1);
INSERT INTO "order_items" VALUES(14,7,'F895RB',1);
INSERT INTO "order_items" VALUES(15,8,'3XBOTN',10);
INSERT INTO "order_items" VALUES(16,8,'3L7RCZ',10);
INSERT INTO "order_items" VALUES(17,9,'S72AM3',5);
INSERT INTO "order_items" VALUES(18,9,'2G3280',4);
INSERT INTO "order_items" VALUES(19,10,'MIO8YV',2);
INSERT INTO "order_items" VALUES(20,10,'UER2QD',2);
INSERT INTO "order_statuses" VALUES(1,'Завершен');
INSERT INTO "order_statuses" VALUES(8,'Новый');
INSERT INTO "orders" VALUES(1,'2025-02-27','2025-04-20',1,7,901,1);
INSERT INTO "orders" VALUES(2,'2024-09-28','2025-04-21',11,8,902,1);
INSERT INTO "orders" VALUES(3,'2025-03-21','2025-04-22',2,9,903,1);
INSERT INTO "orders" VALUES(4,'2025-02-20','2025-04-23',11,10,904,1);
INSERT INTO "orders" VALUES(5,'2025-03-17','2025-04-24',2,7,905,1);
INSERT INTO "orders" VALUES(6,'2025-03-01','2025-04-25',15,8,906,1);
INSERT INTO "orders" VALUES(7,NULL,'2025-04-26',3,9,907,1);
INSERT INTO "orders" VALUES(8,'2025-03-31','2025-04-27',19,10,908,8);
INSERT INTO "orders" VALUES(9,'2025-04-02','2025-04-28',5,9,909,8);
INSERT INTO "orders" VALUES(10,'2025-04-03','2025-04-29',19,10,910,8);
INSERT INTO "pickup_points" VALUES(1,'420151, г. Лесной, ул. Вишневая, 32');
INSERT INTO "pickup_points" VALUES(2,'125061, г. Лесной, ул. Подгорная, 8');
INSERT INTO "pickup_points" VALUES(3,'630370, г. Лесной, ул. Шоссейная, 24');
INSERT INTO "pickup_points" VALUES(4,'400562, г. Лесной, ул. Зеленая, 32');
INSERT INTO "pickup_points" VALUES(5,'614510, г. Лесной, ул. Маяковского, 47');
INSERT INTO "pickup_points" VALUES(6,'410542, г. Лесной, ул. Светлая, 46');
INSERT INTO "pickup_points" VALUES(7,'620839, г. Лесной, ул. Цветочная, 8');
INSERT INTO "pickup_points" VALUES(8,'443890, г. Лесной, ул. Коммунистическая, 1');
INSERT INTO "pickup_points" VALUES(9,'603379, г. Лесной, ул. Спортивная, 46');
INSERT INTO "pickup_points" VALUES(10,'603721, г. Лесной, ул. Гоголя, 41');
INSERT INTO "pickup_points" VALUES(11,'410172, г. Лесной, ул. Северная, 13');
INSERT INTO "pickup_points" VALUES(12,'614611, г. Лесной, ул. Молодежная, 50');
INSERT INTO "pickup_points" VALUES(13,'454311, г.Лесной, ул. Новая, 19');
INSERT INTO "pickup_points" VALUES(14,'660007, г.Лесной, ул. Октябрьская, 19');
INSERT INTO "pickup_points" VALUES(15,'603036, г. Лесной, ул. Садовая, 4');
INSERT INTO "pickup_points" VALUES(16,'394060, г.Лесной, ул. Фрунзе, 43');
INSERT INTO "pickup_points" VALUES(17,'410661, г. Лесной, ул. Школьная, 50');
INSERT INTO "pickup_points" VALUES(18,'625590, г. Лесной, ул. Коммунистическая, 20');
INSERT INTO "pickup_points" VALUES(19,'625683, г. Лесной, ул. 8 Марта');
INSERT INTO "pickup_points" VALUES(20,'450983, г.Лесной, ул. Комсомольская, 26');
INSERT INTO "pickup_points" VALUES(21,'394782, г. Лесной, ул. Чехова, 3');
INSERT INTO "pickup_points" VALUES(22,'603002, г. Лесной, ул. Дзержинского, 28');
INSERT INTO "pickup_points" VALUES(23,'450558, г. Лесной, ул. Набережная, 30');
INSERT INTO "pickup_points" VALUES(24,'344288, г. Лесной, ул. Чехова, 1');
INSERT INTO "pickup_points" VALUES(25,'614164, г.Лесной,  ул. Степная, 30');
INSERT INTO "pickup_points" VALUES(26,'394242, г. Лесной, ул. Коммунистическая, 43');
INSERT INTO "pickup_points" VALUES(27,'660540, г. Лесной, ул. Солнечная, 25');
INSERT INTO "pickup_points" VALUES(28,'125837, г. Лесной, ул. Шоссейная, 40');
INSERT INTO "pickup_points" VALUES(29,'125703, г. Лесной, ул. Партизанская, 49');
INSERT INTO "pickup_points" VALUES(30,'625283, г. Лесной, ул. Победы, 46');
INSERT INTO "pickup_points" VALUES(31,'614753, г. Лесной, ул. Полевая, 35');
INSERT INTO "pickup_points" VALUES(32,'426030, г. Лесной, ул. Маяковского, 44');
INSERT INTO "pickup_points" VALUES(33,'450375, г. Лесной ул. Клубная, 44');
INSERT INTO "pickup_points" VALUES(34,'625560, г. Лесной, ул. Некрасова, 12');
INSERT INTO "pickup_points" VALUES(35,'630201, г. Лесной, ул. Комсомольская, 17');
INSERT INTO "pickup_points" VALUES(36,'190949, г. Лесной, ул. Мичурина, 26');
INSERT INTO "products" VALUES('PMEZMH','Детский игровой набор машинок Щенячий патруль / Dogs mini . 9 героев + 9 инерфионных машинок','шт.',1414.0,1,1,1,22,50,'Детский набор машинок с героями мультсериала «Щенячий патруль» подойдет как для мальчиков, так и для девочек. В детский набор входит 9 фигурок щенков спасателей. ','products/1.JPG');
INSERT INTO "products" VALUES('BPV4MM','Конструктор Гарри Поттер Сова Букля 630 деталей совместим с lego harry potter, лего совместимый)','шт.',771.0,2,1,2,15,26,'Коллекционная модель Букля состоит из множества потрясающих элементов, а также специального механизма внутри. С его помощью можно плавно поднимать-опускать крылья птицы.','products/2.JPG');
INSERT INTO "products" VALUES('JVL42J','Музыкальные инструменты для детей, ксилофон, барабаны, развивающие игрушки, игрушки для детей','шт.',2750.0,2,3,3,15,0,'Откройте мир музыки для вашего ребенка с этой уникальной игрушкой! Это многофункциональное музыкальное чудо объединяет в себе всё, что нужно для творческого развития.','products/3.JPG');
INSERT INTO "products" VALUES('F895RB','Машинка игрушка диско шар светящаяся музыкальная','шт.',368.0,4,1,4,6,7,'Светящаяся музыкальная машина с диско шаром переливается разными цветами, играет ритмичные мелодии, объезжает препятствия и крутится, поэтому с ней точно не будет скучно.','products/4.JPG');
INSERT INTO "products" VALUES('3XBOTN','Игровой набор Hot Wheels Action Loop Cyclone Challenge Track, с машинкой и удобным хранением, HTK16','шт.',3426.0,4,3,1,10,21,'Игровой набор Hot Wheels Action Loop Cyclone Challenge Track - это уникальная игра, которая позволит вам испытать себя и своих друзей в скорости и ловкости. Этот набор состоит из металлической дорожки с циклоном, которая создает потрясающий эффект и добавляет дополнительную сложность в игру.','products/5.JPG');
INSERT INTO "products" VALUES('3L7RCZ','Игровой набор с деревянными машинками Стройплощадка Кран-Паркс, Junion','шт.',7400.0,4,6,1,15,0,'Игровой набор «Стройплощадка Кран-Паркс Junion» — это большая игрушечная парковка с деревянными машинками и настоящим подъёмным краном, придуманная в Яндексе настоящими родителями.','products/6.JPG');
INSERT INTO "products" VALUES('S72AM3','Синтезатор детский с микрофоном 61 клавиша','шт.',1749.0,7,6,3,10,35,'Откройте для ребенка дверь в мир музыки с детским синтезатором! Этот компактный инструмент с микрофоном станет верным другом для юных музыкантов, помогая им развивать творческий потенциал и получать удовольствие от игры.','products/7.JPG');
INSERT INTO "products" VALUES('2G3280','Деревянный игровой набор JUNION Стройплощадка "Кран-Паркс" с подъёмным, строительным краном и машинками, 18 предметов, подвижные элементы','шт.',1624.0,8,6,1,9,20,'Игровой набор «Стройплощадка Кран-Паркс Junion» — это большая игрушечная парковка с деревянными машинками и настоящим подъёмным краном, придуманная в Яндексе настоящими родителями.','products/8.JPG');
INSERT INTO "products" VALUES('MIO8YV','Музыкальная игрушка интерактивная Пульт, детский прорезыватель для малышей','шт.',305.0,8,3,3,9,31,'Музыкальная игрушка интерактивная Пульт, детский прорезыватель для малышей','products/9.JPG');
INSERT INTO "products" VALUES('UER2QD','Большой набор опытов и экспериментов для детей 14 в 1','шт.',2506.0,8,3,1,8,27,'Большой набор опытов и экспериментов для детей 14 в 1','products/10.JPG');
INSERT INTO "roles" VALUES(1,'Администратор');
INSERT INTO "roles" VALUES(4,'Менеджер');
INSERT INTO "roles" VALUES(7,'Авторизированный клиент');
INSERT INTO "suppliers" VALUES(1,'Pikeshop');
INSERT INTO "suppliers" VALUES(2,'Playbig');
INSERT INTO "suppliers" VALUES(4,'Knauf');
INSERT INTO "suppliers" VALUES(7,'CHILITOY');
INSERT INTO "suppliers" VALUES(8,'Vinylon');
INSERT INTO "users" VALUES(1,1,'Ворсин Петр Евгеньевич','94d5ous@gmail.com','uzWC67');
INSERT INTO "users" VALUES(2,1,'Старикова Елена Павловна','uth4iz@mail.com','2L6KZG');
INSERT INTO "users" VALUES(3,1,'Одинцов Серафим Артёмович','yzls62@outlook.com','JlFRCZ');
INSERT INTO "users" VALUES(4,4,'Михайлюк Анна Вячеславовна','1diph5e@tutanota.com','8ntwUp');
INSERT INTO "users" VALUES(5,4,'Ситдикова Елена Анатольевна','tjde7c@yahoo.com','YOyhfR');
INSERT INTO "users" VALUES(6,4,'Никифорова Весения Николаевна','wpmrc3do@tutanota.com','RSbvHv');
INSERT INTO "users" VALUES(7,7,'Степанов Михаил Артёмович','5d4zbu@tutanota.com','rwVDh9');
INSERT INTO "users" VALUES(8,7,'Ворсин Петр Евгеньевич','ptec8ym@yahoo.com','LdNyos');
INSERT INTO "users" VALUES(9,7,'Старикова Елена Павловна','1qz4kw@mail.com','gynQMT');
INSERT INTO "users" VALUES(10,7,'Сазонов Руслан Германович','4np6se@mail.com','AtnDjr');
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('roles',10);
INSERT INTO "sqlite_sequence" VALUES('users',10);
INSERT INTO "sqlite_sequence" VALUES('suppliers',10);
INSERT INTO "sqlite_sequence" VALUES('manufacturers',10);
INSERT INTO "sqlite_sequence" VALUES('categories',10);
INSERT INTO "sqlite_sequence" VALUES('pickup_points',36);
INSERT INTO "sqlite_sequence" VALUES('order_statuses',10);
INSERT INTO "sqlite_sequence" VALUES('order_items',20);
