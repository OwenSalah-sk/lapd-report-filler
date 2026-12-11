# 自备资源

项目内置 `lspd-brand.png` 徽章和 `default_penal_code.json` 法条索引。索引取自《圣安地列斯州法典》，收录 464 条带编号的标题。搜索支持中英文标题、法典名称和编号。候选列表与报告均标明所属法典，以区分跨卷重复的编号。

内置的 `opening_animation.png` 随 Windows EXE 打包。每次启动都会尝试播放开屏动画，加载最多等待 10 秒。播放结束、加载超时或出错时进入表单。

如需自定义，可在源码目录或 EXE 同级的 `assets` 文件夹放置以下有权使用的文件。

| 文件 | 用途 |
| --- | --- |
| `assets/seal.png` | 报告徽章和水印 |
| `assets/seal_128.png` | 界面徽章，缺省时尝试读取 `seal.png` |
| `assets/app.ico` | Windows 窗口和打包图标 |
| `assets/opening_animation.png` | 可替换内置开场动效的 APNG，至少两帧 |
| `assets/penal_code.json` | 罪名搜索、联想和多选 |

`penal_code.json` 也可直接放在程序或 EXE 的同级目录以优先加载。重新启动后，自备库会替换内置库。以下条目用于演示文件格式。

```json
{
  "charges": [
    {"zh": "示例事件", "en": "Example Incident", "code": "RP-01"}
  ]
}
```

搜索不到匹配条目时，可输入自定义罪名后按 Enter 添加。
