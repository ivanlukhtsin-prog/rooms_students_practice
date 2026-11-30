-- Returns every room and the number of students living in it.
-- LEFT JOIN keeps rooms without students in the result with a count of 0.

SELECT
    r.id,
    r.name,
    COUNT(s.id) AS student_count
FROM dbo.rooms AS r
LEFT JOIN dbo.students AS s ON s.room = r.id
GROUP BY r.id, r.name
ORDER BY r.id;
