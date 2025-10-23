-- 修复pages_activitypage表中的外键约束问题
-- 将引用不存在图片的外键设置为NULL

-- 1. 首先查看有多少条损坏的记录
SELECT 
    pa.id as page_id, 
    pa.cover_image_id, 
    wi.id as image_exists
FROM pages_activitypage pa
LEFT JOIN wagtailimages_image wi ON pa.cover_image_id = wi.id
WHERE pa.cover_image_id IS NOT NULL AND wi.id IS NULL;

-- 2. 修复损坏的外键引用 - 将不存在的图片ID设置为NULL
UPDATE pages_activitypage 
SET cover_image_id = NULL 
WHERE cover_image_id IS NOT NULL 
AND cover_image_id NOT IN (SELECT id FROM wagtailimages_image);

-- 3. 验证修复结果
SELECT 
    COUNT(*) as total_pages,
    COUNT(cover_image_id) as pages_with_images,
    COUNT(*) - COUNT(cover_image_id) as pages_without_images
FROM pages_activitypage;

-- 4. 检查是否还有其他表有类似问题
SELECT 
    'pages_activitypage' as table_name,
    COUNT(*) as broken_refs
FROM pages_activitypage pa
LEFT JOIN wagtailimages_image wi ON pa.cover_image_id = wi.id
WHERE pa.cover_image_id IS NOT NULL AND wi.id IS NULL

UNION ALL

-- 检查其他可能的图片外键表
SELECT 
    'other_tables' as table_name,
    COUNT(*) as broken_refs
FROM (
    -- 这里可以添加其他表的检查，如果有的话
    SELECT 0 as dummy
) subquery;
