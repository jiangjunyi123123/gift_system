# 吾悦有礼 · 礼品/喜糖管理系统 — 项目评估与建议

> 评估日期：2025 年 2 月

---

## 一、项目概述

面向线下喜糖/伴手礼门店的进销存与订单管理系统，覆盖商品、分类、库存、销售、采购、生产、供应商、物流等完整业务流程，支持 Web 浏览器和 Android App 多端访问。

**技术栈**：Django 5.2 + DRF + MySQL | React + Vite + Ant Design Mobile | Capacitor / Tauri

---

## 二、优点总结

| 维度 | 评价 |
|------|------|
| 业务完整性 | 覆盖进销存、采购、生产、客户、供应商全流程 |
| 技术选型 | 主流、成熟，前后端分离清晰 |
| 部署文档 | `docs/DEPLOY.md` 详细，可操作性强 |
| 环境配置 | `.env` + python-dotenv 规范 |
| 多端支持 | Web + Android + 桌面（Tauri） |

---

## 三、建议与改进项

### 1. 安全配置（高优先级）

| 问题 | 建议 | 状态 |
|------|------|------|
| `CORS_ALLOW_ALL_ORIGINS = True` | 生产环境应关闭，仅开发时开启 | 已建议修改 |
| 默认数据库密码 `123456` | 生产必须通过 `.env` 覆盖 | 需人工配置 |
| 快递 100 API Key 写死在代码 | 生产环境应仅从环境变量读取 | 已建议修改 |
| `SECRET_KEY` 有默认值 | 生产环境强制要求设置环境变量 | 文档已说明 |

### 2. 项目结构（中优先级）

| 问题 | 建议 |
|------|------|
| 根目录杂乱 | 将 `check_*.py`、`fix_*.py`、`create_*.py` 等迁移到 `scripts/` |
| Excel / CSV 数据文件 | 移至 `data/` 或加入 `.gitignore` |
| 测试文件分散 | `test_*.py` 移至 `tests/` 或各 app 的 `tests.py` |

### 3. 测试与质量（中优先级）

| 问题 | 建议 |
|------|------|
| 缺少自动化测试 | 为核心 API（订单、库存、登录）编写 pytest 用例 |
| `categories/tests.py` 等为空 | 至少增加 smoke test |

### 4. 依赖管理（低优先级）

| 问题 | 建议 |
|------|------|
| Celery、Redis 已引入未使用 | 明确用途（如异步任务、缓存）或移除 |
| `requirements.txt` 部分未锁版本 | 生产部署建议 `pip freeze > requirements.lock` |

### 5. 文档与清理（低优先级）

| 问题 | 建议 |
|------|------|
| `WAREHOUSE_SYSTEM_README.md` 等为空 | 补充或删除 |
| Vue 遗留（`vite-plugin-vue-devtools`） | 项目已用 React，可移除 |
| `App.vue` 与 `App.jsx` 共存 | 确认后删除未使用文件 |

---

## 四、已实施的修改

1. **CORS 配置**：生产环境 (`DEBUG=False`) 下关闭 `CORS_ALLOW_ALL_ORIGINS`
2. **快递 100 API**：生产环境仅从环境变量读取，无则报错提醒
3. **根目录 .gitignore**：忽略 Python 缓存、IDE 配置、敏感文件等

---

## 五、推荐后续步骤

1. **短期**：按 `.env.example` 配置生产环境变量，重启服务验证
2. **中期**：整理 `scripts/`，编写基础 API 测试
3. **长期**：如使用 Celery，补充异步任务与 Redis 配置；完善监控与日志

---

*本文档由项目评估生成，可根据实际进度更新。*
