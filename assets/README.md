# 自备资源

程序支持以下可选文件。请使用你有权使用的资源。

| 文件 | 用途 |
| --- | --- |
| `assets/seal.png` | 报告徽章和水印 |
| `assets/seal_128.png` | 界面徽章，缺省时尝试读取 `seal.png` |
| `assets/app.ico` | Windows 窗口和打包图标 |
| `assets/opening_animation.png` | PNG 或 APNG 启动画面 |
| `assets/penal_code.json` | 罪名搜索、联想和多选 |

`penal_code.json` 可放在上述位置，也可放在程序或 EXE 的同级目录以优先加载。示例条目为虚构内容，仅用于演示文件格式。

```json
{
  "charges": [
    {"zh": "示例事件", "en": "Example Incident", "code": "RP-01"}
  ]
}
```

未提供法条库时，可直接输入并按 Enter 添加条目。
