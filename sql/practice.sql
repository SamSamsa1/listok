-- PostgreSQL. Выполнять весь файл целиком в учебной базе после инициализации API.
-- В конце откатим только демонстрационные изменения этой транзакции.
BEGIN;
INSERT INTO categories(owner, name, normalized)
VALUES ('sql-exercise', 'Практика', 'практика');

INSERT INTO notes(owner, title, body, searchable, pinned, category_id, updated_at)
SELECT owner, 'Защита', 'Показать API', 'защита показать api', false, id, '2026-12-01T10:00:00+00:00'
FROM categories WHERE owner='sql-exercise' AND normalized='практика';

UPDATE notes SET pinned=true WHERE owner='sql-exercise' AND title='Защита';

SELECT n.title, n.pinned, c.name AS category
FROM notes AS n JOIN categories AS c ON c.id=n.category_id AND c.owner=n.owner
WHERE n.owner='sql-exercise' ORDER BY n.id DESC LIMIT 10 OFFSET 0;

DELETE FROM notes WHERE owner='sql-exercise';
DELETE FROM categories WHERE owner='sql-exercise';
ROLLBACK;
