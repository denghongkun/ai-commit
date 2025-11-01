# AI Commit Message Generator 🤖

一个基于 AI 的智能 Git 提交信息生成器，自动分析代码变更并生成规范的提交信息。

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Open Source](https://img.shields.io/badge/Open%20Source-Yes!-brightgreen.svg)

## ✨ 功能亮点

- 🧠 **智能分析** - 使用本地 AI 模型理解代码变更
- ⚡ **快速生成** - 针对提交信息优化的小模型，响应迅速
- 📝 **规范提交** - 遵循约定式提交(Conventional Commits)规范
- 🔒 **完全离线** - 所有处理在本地完成，保护代码隐私
- 🎯 **简单易用** - 一行命令即可生成专业提交信息

## 🛠️ 技术架构

```
用户输入 → Git Diff → AI 分析 → 生成提交信息 → 用户确认 → Git Commit
     ↓          ↓          ↓           ↓           ↓         ↓
  ai-commit  获取变更   Ollama本地   llama3.2模型  交互式确认  执行提交
```

**技术栈**：
- **语言**: Python 3.8+
- **AI引擎**: Ollama + llama3.2:1b
- **Git操作**: GitPython
- **命令行**: Click
- **界面美化**: Colorama

## 📦 安装指南

### 前提条件

1. **安装 Python 3.8+**
   ```bash
   # 从 https://python.org 下载安装
   ```

2. **安装 Ollama**
   ```bash
   # 从 https://ollama.ai 下载安装
   ```

3. **下载 AI 模型**
   ```bash
   ollama pull llama3.2:1b
   ```

### 安装 AI Commit

**方法一：从源码安装**
```bash
git clone https://github.com/your-username/ai-commit.git
cd ai-commit
pip install -e .
```

**方法二：从 PyPI 安装（发布后）**
```bash
pip install ai-commit
```

## 🚀 使用方法

### 基本使用

1. **准备提交**：
   ```bash
   git add .
   ```

2. **生成提交信息**：
   ```bash
   ai-commit
   ```

3. **选择操作**：
   - `Y` - 确认并提交
   - `e` - 编辑提交信息
   - `n` - 取消提交

### 使用示例

**场景1：新增功能**
```bash
# 创建新文件
echo "def new_feature():" > feature.py
echo "    return 'Hello AI'" >> feature.py

git add .
ai-commit
# 生成: feat: add new_feature function
```

**场景2：修复bug**
```bash
# 修改现有文件
echo "# Fix important bug" >> bug.py

git add .
ai-commit --dry-run  # 预览模式
```

**场景3：预览模式**
```bash
ai-commit --dry-run
```

### 高级选项

```bash
# 使用特定模型
ai-commit --model llama3.2:3b

# 指定 Ollama 服务地址
ai-commit --host http://localhost:11434

# 只生成不提交
ai-commit --dry-run
```

## 🎯 演示截图

### 工作流程演示
```
🤖 AI Commit Message Generator
Model: llama3.2:1b (fast)
🔍 Checking Ollama...
✅ llama3.2:1b is ready!
📝 Analyzing changes...
🧠 Generating message...

✅ Commit message:
feat: add user authentication and login functionality

Choose an option:
[Y] Confirm and commit
[e] Edit message  
[n] Cancel
```

### 成功提交示例
```bash
[master a1b2c3d] feat: add calculate_sum function to math utils
 1 file changed, 5 insertions(+)
✅ Successfully committed!
```

## 🔧 配置说明

### 模型配置

项目默认使用 `llama3.2:1b` 模型，平衡了速度与准确性。您也可以使用其他模型：

```bash
# 可用模型
ollama pull llama3.2:3b    # 中等模型
ollama pull codellama:7b   # 代码专用模型

# 使用指定模型
ai-commit --model llama3.2:3b
```

### Git 配置建议

为避免换行符问题，建议配置：

```bash
git config core.autocrlf input
```

## 🤝 参与贡献

我们欢迎各种形式的贡献！请参阅 [CONTRIBUTING.md](CONTRIBUTING.md) 了解如何参与项目开发。

## 📄 开源协议

本项目采用 MIT 协议 - 查看 [LICENSE](LICENSE) 文件了解详情。

## ❓ 常见问题

**Q: 为什么连接 Ollama 失败？**  
A: 请确保已运行 `ollama serve` 并下载了相应模型。

**Q: 提交信息格式不正确？**  
A: 可以选择 `[e]` 编辑或优化提示词模板。

**Q: 支持哪些 Git 操作？**  
A: 支持所有标准的 Git 工作流，包括分支、合并等。

## 🐛 问题反馈

如果您遇到问题，请通过 [GitHub Issues](https://github.com/denghongkun/ai-commit/issues) 反馈。

---

⭐ 如果这个项目对您有帮助，请给我们一个 Star！