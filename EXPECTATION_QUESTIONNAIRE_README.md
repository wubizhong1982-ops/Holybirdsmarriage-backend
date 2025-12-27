# 期望问卷功能说明

## 功能概述

期望问卷是一个特殊的问卷，用于让用户填写他们希望匹配的对象的条件。与注册问卷不同，期望问卷中的问题不是新建的，而是从所有注册问卷的问题中选择引用的。

## 主要特性

1. **问题引用机制**：期望问卷中的问题直接引用注册问卷中的原问题
2. **单一章节**：期望问卷有且只有一个章节
3. **级联删除**：当原问题被删除或修改时，期望问卷中的引用也会自动删除
4. **完整管理功能**：支持新增、编辑、删除引用，以及调整顺序

## 数据库结构

### 新增表：expectation_question_references

```sql
CREATE TABLE expectation_question_references (
    id UUID PRIMARY KEY,
    expectation_section_id UUID NOT NULL,  -- 期望问卷的section ID
    referenced_question_id UUID NOT NULL,   -- 引用的原问题ID
    order_index INTEGER NOT NULL,           -- 在期望问卷中的顺序
    created_at TIMESTAMP NOT NULL,
    updated_at TIMESTAMP NOT NULL,
    FOREIGN KEY (expectation_section_id) REFERENCES questionnaire_sections(id) ON DELETE CASCADE,
    FOREIGN KEY (referenced_question_id) REFERENCES questions(id) ON DELETE CASCADE,
    UNIQUE (expectation_section_id, order_index)
);
```

## 使用步骤

### 1. 创建数据库表

执行 SQL 脚本创建表：

```bash
# 在数据库中执行
psql -U your_user -d your_database -f database/create_expectation_question_references_table.sql
```

### 2. 初始化期望问卷

运行初始化脚本创建期望问卷和章节：

```bash
python database/create_expectation_questionnaire.py
```

这将创建：
- 一个名为 `expectation_questionnaire` 的问卷
- 一个名为 `expectation_section` 的章节

### 3. 访问期望问卷管理

1. 登录系统
2. 在首页的"期望问卷"部分，点击"编辑期望问卷"按钮
3. 或直接访问：`/business/sections/<section_id>/expectation-questions/`

### 4. 管理期望问卷问题

#### 添加问题引用

1. 点击"选择问题"按钮
2. 在弹出的模态框中，浏览所有注册问卷的问题
3. 点击想要引用的问题（已引用的问题会显示"已引用"标记，无法重复选择）
4. 选择后会自动保存并刷新页面

#### 编辑引用

1. 在问题列表中，点击"编辑"按钮
2. 可以：
   - 更换引用的原问题（点击"更换引用的原问题"按钮）
   - 调整顺序（修改"顺序"字段）
3. 点击"保存"完成修改

#### 删除引用

1. 在问题列表中，点击"删除"按钮
2. 确认删除

#### 调整顺序

在编辑引用时，可以修改"顺序"字段来调整问题在期望问卷中的显示顺序。

## API 接口

### 获取期望问卷问题列表

```
GET /business/api/business/expectation-questions/?section_id=<section_id>
```

### 获取单个引用

```
GET /business/api/business/expectation-questions/<reference_id>/
```

### 创建问题引用

```
POST /business/api/business/expectation-questions/
Body: {
    "expectation_section": "<section_id>",
    "referenced_question_id": "<question_id>",
    "order_index": 1
}
```

### 更新问题引用

```
PUT /business/api/business/expectation-questions/<reference_id>/
Body: {
    "referenced_question_id": "<new_question_id>",  // 可选：更换引用的原问题
    "order_index": 2  // 可选：调整顺序
}
```

### 删除问题引用

```
DELETE /business/api/business/expectation-questions/<reference_id>/
```

### 获取可用问题列表

```
GET /business/api/business/available-questions/?expectation_section_id=<section_id>
```

返回所有注册问卷中的问题，按问卷和章节分组，并标记哪些已被引用。

## 文件结构

### 新增/修改的文件

1. **数据库脚本**
   - `database/create_expectation_question_references_table.sql` - 创建引用表
   - `database/create_expectation_questionnaire.py` - 初始化期望问卷

2. **模型**
   - `holy_marriage_backend/business/models/models.py` - 添加 `ExpectationQuestionReference` 模型

3. **视图**
   - `holy_marriage_backend/pages/views.py` - 添加期望问卷相关视图和 API

4. **模板**
   - `holy_marriage_backend/templates/pages/home.html` - 添加期望问卷显示
   - `holy_marriage_backend/templates/components/expectation_questionnaire_card.html` - 期望问卷卡片组件
   - `holy_marriage_backend/templates/pages/expectation_questions_management.html` - 期望问卷问题管理页面
   - `holy_marriage_backend/templates/components/expectation_question_table_row.html` - 期望问卷问题表格行组件

5. **URL 路由**
   - `holy_marriage_backend/pages/urls.py` - 添加期望问卷相关路由

## 注意事项

1. **级联删除**：当原问题被删除时，期望问卷中的引用会自动删除（数据库外键约束）
2. **唯一性约束**：
   - 同一个 section 中，order_index 必须唯一
   - 同一个 section 中，不能重复引用同一个问题
3. **问题状态**：只有活跃的问题（`is_active=True`）才会在可用问题列表中显示
4. **期望问卷标识**：期望问卷通过 `name='expectation_questionnaire'` 来识别

## 后续开发建议

1. **匹配算法**：基于期望问卷的答案和注册问卷的答案进行匹配
2. **答案存储**：为期望问卷创建专门的答案表，或复用现有的 `ClientAnswers` 表
3. **匹配度计算**：根据期望条件和实际条件计算匹配度
4. **匹配结果展示**：在匹配邮件中显示匹配度信息



