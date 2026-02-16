-- VulnCorp データベース初期化スクリプト
-- VULN: A02 - パスワードが平文/MD5で保存されている
-- Blackbox: DB取得後 john/hashcat で解析
-- Whitebox: See solutions/A02_cryptographic_failures.md

DROP TABLE IF EXISTS comments CASCADE;
DROP TABLE IF EXISTS posts CASCADE;
DROP TABLE IF EXISTS files CASCADE;
DROP TABLE IF EXISTS users CASCADE;

-- ユーザーテーブル
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    password_hash_type VARCHAR(20) DEFAULT 'plaintext',
    email VARCHAR(100),
    full_name VARCHAR(100),
    department VARCHAR(50),
    role VARCHAR(20) DEFAULT 'user',
    phone VARCHAR(20),
    card_number VARCHAR(20),
    internal_memo TEXT,
    preferences TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 掲示板投稿テーブル
CREATE TABLE posts (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    author_id INTEGER REFERENCES users(id),
    category VARCHAR(50) DEFAULT '一般',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- コメントテーブル
CREATE TABLE comments (
    id SERIAL PRIMARY KEY,
    post_id INTEGER REFERENCES posts(id) ON DELETE CASCADE,
    content TEXT NOT NULL,
    author_id INTEGER REFERENCES users(id),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ファイルテーブル
CREATE TABLE files (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    filepath VARCHAR(500) NOT NULL,
    description TEXT,
    uploaded_by INTEGER REFERENCES users(id),
    department VARCHAR(50),
    is_confidential BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ===== シードデータ =====

-- VULN: A02 - 平文/MD5/bcryptが混在（意図的）
-- VULN: A05 - デフォルト管理者認証情報 admin/admin123
INSERT INTO users (username, password, password_hash_type, email, full_name, department, role, phone, card_number, internal_memo) VALUES
('admin',     'admin123',                                          'plaintext', 'admin@vulncorp.local',     '管理者',       'IT部',       'admin',   '03-1234-5678', '4111-1111-1111-1111', 'システム管理者アカウント。全権限あり。'),
('tanaka',    '5f4dcc3b5aa765d61d8327deb882cf99',                  'md5',       'tanaka@vulncorp.local',    '田中 太郎',    '営業部',     'manager', '03-2345-6789', '4222-2222-2222-2222', '営業部長。来月昇進予定。年収800万。'),
('suzuki',    'password',                                          'plaintext', 'suzuki@vulncorp.local',    '鈴木 花子',    '人事部',     'user',    '03-3456-7890', '4333-3333-3333-3333', '人事部。採用担当。'),
('yamada',    '$2b$12$LJ3m4ys3Lg2dEX5K5AxMDeYvOHSbhJMHVqH3KUOBCP/jKb5Eerldi', 'bcrypt', 'yamada@vulncorp.local', '山田 健一', '開発部', 'user', '03-4567-8901', '4444-4444-4444-4444', '開発部エンジニア。セキュリティ意識高い。'),
('sato',      '123456',                                            'plaintext', 'sato@vulncorp.local',      '佐藤 美咲',    '経理部',     'user',    '03-5678-9012', '4555-5555-5555-5555', '経理部。経費精算システム管理。'),
('takahashi', '0d107d09f5bbe40cade3de5c71e9e9b7',                  'md5',       'takahashi@vulncorp.local',  '高橋 大輔',   '総務部',     'user',    '03-6789-0123', '4666-6666-6666-6666', '総務部。備品管理担当。'),
('watanabe',  'watanabe',                                          'plaintext', 'watanabe@vulncorp.local',   '渡辺 さくら', 'マーケティング部', 'user', '03-7890-1234', '4777-7777-7777-7777', 'マーケティング部。SNS担当。'),
('ito',       'd8578edf8458ce06fbc5bb76a58c5ca4',                  'md5',       'ito@vulncorp.local',        '伊藤 誠',     '開発部',     'user',    '03-8901-2345', '4888-8888-8888-8888', '開発部。バックエンド担当。'),
('kobayashi', '$2b$12$92IXUNpkjO0rOQ5byMi.Ye4oKoEa3Ro9llC/.og/at2.uheWG/igi', 'bcrypt', 'kobayashi@vulncorp.local', '小林 裕子', '法務部', 'user', '03-9012-3456', '4999-9999-9999-9999', '法務部。契約書レビュー担当。'),
('nakamura',  'test',                                              'plaintext', 'nakamura@vulncorp.local',   '中村 翔太',   'IT部',       'intern',  '03-0123-4567', NULL,                  'インターン。2024年4月入社予定。');

-- 掲示板投稿
INSERT INTO posts (title, content, author_id, category) VALUES
('【重要】年末セキュリティ研修のお知らせ', '社員各位

情報セキュリティ部より、年末セキュリティ研修についてお知らせいたします。

■ 日時：12月20日（金）14:00〜16:00
■ 場所：本社5F大会議室
■ 対象：全社員（必須参加）

内容：
1. フィッシングメール対策
2. パスワード管理の重要性
3. インシデント発生時の対応フロー

参加できない方は、上長経由でIT部までご連絡ください。', 1, 'お知らせ'),

('システムメンテナンスのお知らせ（1/15）', '社員各位

下記の日程でシステムメンテナンスを実施します。

■ 日時：1月15日（水）22:00〜翌6:00
■ 対象：社内ポータル、メールシステム
■ 影響：上記時間帯はシステムをご利用いただけません

ご不便をおかけしますが、ご理解のほどよろしくお願いいたします。

IT部 管理者', 1, 'メンテナンス'),

('新入社員紹介：中村翔太さん', 'みなさん、こんにちは！営業部の田中です。

IT部に新しくインターンとして中村翔太さんが加わりました！
大学では情報工学を専攻しており、Webアプリケーション開発が得意だそうです。

見かけたら気軽に声をかけてあげてください。
よろしくお願いします！', 2, '一般'),

('忘年会のお知らせ', '今年も忘年会を開催します！🎉

■ 日時：12月27日（金）19:00〜
■ 場所：新宿 居酒屋「つぼ八」
■ 会費：4,000円（新入社員は無料）
■ 幹事：渡辺さくら

参加される方は12/20までに渡辺さんへ連絡をお願いします。
たくさんのご参加お待ちしています！', 7, '一般'),

('【注意】不審なメールについて', '社員各位

最近、社内を装ったフィッシングメールが確認されています。

■ 件名例：「【緊急】パスワード変更のお願い」
■ 特徴：送信元が外部ドメイン、リンク先が不審なURL

以下の点にご注意ください：
1. 不審なリンクはクリックしない
2. 添付ファイルを安易に開かない
3. 不審に感じたらIT部に報告

IT部 管理者', 1, 'セキュリティ');

-- コメント
INSERT INTO comments (post_id, content, author_id) VALUES
(1, '了解しました。参加します！', 3),
(1, '当日の資料は事前に配布されますか？', 5),
(4, '参加します！楽しみです😊', 3),
(4, '私も参加します。アレルギーがあるので幹事さんに別途連絡します。', 9),
(5, 'フィッシングメール、私にも来ていました。気をつけます。', 6);

-- ファイル情報（ダウンロード機能用）
INSERT INTO files (filename, filepath, description, uploaded_by, department, is_confidential) VALUES
('社外秘_売上報告書_2024Q3.pdf', 'data/社外秘_売上報告書_2024Q3.pdf', '2024年第3四半期売上報告書（社外秘）', 2, '営業部', TRUE),
('議事録_2024Q1_経営会議.txt', 'data/議事録_2024Q1_経営会議.txt', '2024年Q1経営会議議事録', 1, 'IT部', FALSE),
('config_backup.tar.gz', 'data/config_backup.tar.gz', 'サーバー設定バックアップ', 1, 'IT部', TRUE),
('新人研修資料_2024.pdf', 'data/新人研修資料_2024.pdf', '2024年度新人研修資料', 3, '人事部', FALSE),
('社員名簿_2024.xlsx', 'data/社員名簿_2024.xlsx', '全社員名簿（個人情報含む）', 3, '人事部', TRUE);
