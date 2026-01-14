# 医保AI平台 - UI主题设计说明

## 🎨 设计理念

**专业、高端、简洁**的企业级应用风格

- **去掉 AI 感的蓝紫渐变**，采用商务蓝灰色调
- **扁平化设计**，减少阴影和立体效果
- **增加留白**，提升视觉舒适度
- **统一圆角和间距**，保持一致性

---

## 🎨 配色方案

### 主色调
```
主色（Primary）: #2B5F8C - 深蓝灰，专业稳重
悬停（Hover）:    #1E4A6F
激活（Active）:   #153A59
背景色（Bg）:     #E8F0F7
```

### 辅助色
```
成功（Success）: #52C41A - 绿色
警告（Warning）: #FAAD14 - 橙色
错误（Error）:   #F5222D - 红色
信息（Info）:    #1890FF - 蓝色
```

### 中性色
```
主要文字:   #262626 - 深灰
次要文字:   #595959 - 中灰
禁用文字:   #BFBFBF - 浅灰
边框色:     #D9D9D9
分割线:     #F0F0F0
```

### 背景色
```
布局背景:   #F5F7FA - 浅灰蓝
容器背景:   #FFFFFF - 纯白
聚光灯背景: #FAFAFA - 极浅灰
```

---

## 🎨 设计原则

### 1. 扁平化
- 去掉所有渐变效果
- 使用纯色填充
- 减少阴影使用

### 2. 留白
```css
/* 卡片内边距 */
padding: 24px;

/* 表格单元格 */
padding: 16px;

/* 组件间距 */
margin: 8px, 16px, 24px
```

### 3. 圆角统一
```css
小圆角: 2px - Tag
中圆角: 4px - Button, Input
大圆角: 8px - Card, Modal
```

### 4. 字体层级
```css
标题（H2）:    18px, 600 weight
副标题:        16px, 600 weight
正文:          14px, 400 weight
辅助文字:      12px, 400 weight
```

---

## 🎨 组件样式

### Button（按钮）
- 去掉默认阴影
- 悬停时只有轻微阴影
- 主按钮使用深蓝灰色

### Card（卡片）
- 白色背景
- 浅灰边框
- 轻微阴影

### Table（表格）
- 表头使用浅灰背景
- 鼠标悬停时行背景变色
- 边框使用浅灰色

### Input（输入框）
- 聚焦时显示浅蓝色外发光
- 边框颜色过渡动画

### Menu（菜单）
- 选中项使用浅蓝背景
- 圆角卡片样式
- 无边框设计

---

## 📝 使用方法

### 1. 主题已自动应用

主题配置在 `frontend/src/main.tsx` 中，通过 Ant Design 5 的 ConfigProvider 应用：

```typescript
<ConfigProvider
  theme={{
    token: {
      colorPrimary: '#2B5F8C',
      // ... 其他配置
    }
  }}
>
  <App />
</ConfigProvider>
```

### 2. 自定义样式文件

CSS 变量定义在 `frontend/src/styles/theme.css`：

```css
:root {
  --primary-color: #2B5F8C;
  --text-primary: #262626;
  /* ... 更多变量 */
}
```

### 3. 在组件中使用

```tsx
// 使用 Ant Design 组件会自动应用主题
<Button type="primary">提交</Button>

// 使用自定义 CSS 变量
<div style={{ color: 'var(--primary-color)' }}>自定义文字</div>
```

---

## 🎨 对比：修改前 vs 修改后

### 修改前
- ❌ 蓝紫渐变色（太 AI 感）
- ❌ 鲜艳的蓝色 (#1890FF)
- ❌ 强烈的阴影效果
- ❌ 圆角过大

### 修改后
- ✅ 专业蓝灰色 (#2B5F8C)
- ✅ 低饱和度配色
- ✅ 轻微阴影
- ✅ 适度的圆角
- ✅ 更多留白

---

## 🔧 调整主题

### 修改主色调

编辑 `frontend/src/main.tsx`：

```typescript
theme={{
  token: {
    colorPrimary: '#YOUR_COLOR', // 修改这里
  }
}}
```

### 修改其他颜色

参考 Ant Design 5 主题文档：
https://ant.design/docs/react/customize-theme-cn

---

## 📚 参考资源

- [Ant Design 5 主题定制](https://ant.design/docs/react/customize-theme)
- [企业级应用设计指南](https://ant.design/docs/spec/introduce)
- [色彩系统](https://ant.design/docs/spec/colors)

---

**版本**: v1.0
**更新时间**: 2026-01-09
**设计风格**: 专业商务风格
