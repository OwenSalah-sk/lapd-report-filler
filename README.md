# LAPD 报告填写器 / 洛圣都警察局报告填写器

面向 **FiveM 角色扮演**的 Windows 桌面工具，帮助扮演警员等公职角色的玩家，按统一格式快速填写游戏内案件与事件报告。左侧填写，右侧实时预览 A4 版式，可导出 **PDF、PNG、TXT、DOCX**。

可记录案件编号、部门与警员、嫌疑人与相关人员、涉案财物或车辆、案情和处置。报告采用中英双语栏目，具体填写要求以所在服务器的角色扮演规范为准。项目适用于虚构游戏场景，由社区独立维护。

## 开始使用

在 Windows 安装带 Tcl/Tk 的 Python，然后在项目目录运行：

```bat
python -m pip install -r requirements.txt
python lapd_report_app.py
```

左侧填写案件信息，右侧查看预览。可用「示例」查看演示数据，再选择格式并按「导出报告」或 `Ctrl+S`。可先查看[空白 TXT 模板](示例输出/空白模板.txt)。

## 界面与交互

| 区域 | 说明 |
| --- | --- |
| 顶部 | 中英文标题；右侧显示当前版本与可导出格式 |
| 左侧表单 | 分 01 案件信息 / 02 所属部门与人员 / 03 涉案嫌疑人 / 04 目击者·报案人·受害人 / 05 案情详情，内容超出窗口时整列滚动 |
| 右侧预览 | 按 A4 比例实时渲染整页报告，与 PDF / PNG 导出同一版式，带缩放与滚动 |
| 底部工具条 | 四格式切换、示例、清空、导出报告、状态提示 |

交互细节：

- 所有输入框为圆角（8px）描边样式，聚焦时描边由浅灰变深蓝；板块卡片统一 12px 圆角 + 柔和投影，圆角只分这两级
- 全站字体为方正小标宋简体（缺字体时自动回退微软雅黑 / 宋体），英文与数字用 Times New Roman；主标题 19px 纯黑加粗、板块标题 13px 纯黑加粗、字段标签 9px 纯黑常规、正文与输入 11px
- 次要文字统一 #737373（白底对比度 4.7:1，达到 WCAG AA），标题纯黑 #000000，正文 #171717
- 三处滚动条（左侧表单、右侧预览、罪名候选列表）都是自绘胶囊条：整宽 16px、轨道与滑块同宽 12px 严丝合缝、圆角半圆端头、悬停加深
- 点任意空白处即可关闭罪名列表和部门搜索面板，不必找关闭按钮
- 滚轮按指针所在的一侧生效：指针在左栏（含空白处、卡片留白）就滚表单，在右栏就滚预览；多行文本框仍优先自己滚
- 预览与导出文档里的每个小标题都是中英双语（中文在上 / 英文在下，纯文本为「中文 - ENGLISH」），例如「涉案嫌疑人 / SUSPECTS」「案情经过 / NARRATIVE」
- 罪名胶囊按字数自适应宽度，单枚最宽不超过半行，所以短罪名一行能并排两个；特别长的罪名独占一行完整显示
- 字段标签（案件编号、事发时间、案件类别…）用约 72% 的半透明浅底 + 加粗放大区分：标签列一眼可辨，底层水印仍能透出来，不会遮成一块白
- 日期字段右侧带日历按钮，点开为下拉日历表（可翻月、今日高亮、选中深蓝，底部有「今天」一键回填当日日期）；日期下方常驻 `MM/DD/YYYY` 预览行，支持 `2026-12-10`、`12/10/26`、`12-10-2026` 等写法，输入后自动规范为 `12/10/2026`；时间支持 `2240 → 22:40`
- 候选列表与输入框之间固定留 56 px 空位，避免挡住中文输入法的候选条；输入框靠近窗口底部时列表自动翻到输入框上方显示
- 左侧表单与右侧预览之间不再画分隔竖条（也不留悬停色），但**按住两栏交界处仍可横拉**调整左右宽度，双击交界处回到默认 730 px
- 排版节奏：字段标签距输入框 6 px，字段组之间留 18 px；同级多行（人员 / 嫌疑人 / 当事人）只用留白分隔、不画横线，板块之间才有一条极淡的 hairline
- 短字段按内容长度定宽：警号固定 150 px 与姓名同排、出生日期固定宽度、当事人身份选择固定 200 px，不再平均铺满
- 每行的删除「×」默认隐藏，指针移到该行才淡入，其余行保持干净
- 02 的「所属部门」是**带搜索的下拉**：点开面板顶部固定一个搜索框，输入 `Div`、`Detective`、`侦探` 等即时过滤，↑↓ 选择、回车取首条
- 「导出报告」按钮宽度锁定，导出期间文字换成转圈（导出中 ⠴），旁边的示例 / 清空按钮不会跳动
- 02 的「涉案警员」可点「＋ 添加警员」增删多名警员（姓名 + 警号），导出时以「；」并列到「涉案警员 / 警号」栏；报告底部签字栏自动写入**第一名涉案警员的姓名**
- 04 的「目击者 / 报案人、受害人」每行先选身份（目击者 / 报案人 / 受害人）再填姓名，可增删；导出时报案人与受害人并入「报案人 / 受害人」栏并标注身份，目击者单列
- 「涉案嫌疑人」可点「＋ 添加嫌疑人」增加到 10 行，每行含序号、姓名、出生日期（点右侧日历图标弹月历选日，手动输入失焦也会自动规范为 MM/DD/YYYY）、罪名 / 状态、删除按钮；删行后序号自动重排，全部清空时保留一行空行

## 字段

| 区域 | 字段 |
| --- | --- |
| 案件信息 | 案件编号 DR#、案件类别、事发时间、报告时间、事发地点、辖区 / 分区 |
| 所属部门 | 下拉选择（中英双语）：中央行动局 Central Bureau、西部行动局 West Bureau、侦探局 Detective Bureau、反恐与特别行动局 Counter-Terrorism and Special Operations Bureau、帮派与毒品司 Gang and Narcotics Division、空中支援司 Air Support Division、武力使用调查司 Force Investigation Division、内务调查处 Internal Affairs Division |

| 涉案警员 | 可多条：姓名、警员编号（可增删） |
| 当事人 | 可多条：身份（目击者 / 报案人 / 受害人）+ 姓名（可增删） |
| 涉案嫌疑人 | 可多条：姓名、出生日期 DOB、罪名 / 状态（法条联想 + 多选标签，带条款号） |
| 案情详情 | 涉案财物 / 车辆、案情经过 Narrative、处置 / 后续建议 |

## 导出格式

| 格式 | 说明 |
| --- | --- |
| PDF | A4 可打印公文版式：双语抬头、编号卡、字段表、SUSPECTS 表（罪名逐条编号）、长文本区、涉案警员签字栏（含第一名警员姓名）、页脚 |
| PNG | 200 dpi 高清长图，与预览同版式，适合发群、贴论坛 |
| TXT | 纯文本，74 字符宽按词折行，便于复制到游戏内系统或工单平台 |
| DOCX | Word 文档，固定列宽表格，可用 Word / WPS 继续编辑、加签章、补附件 |

导出文件名默认取「案件编号」，例如 `DR-2026-0001.pdf`。

## 项目结构

```text
app_entry.py         打包入口：正常启动从密文解出模块，--dev 输密码走明文源码
boot.py              引导层：解密 marshal 字节码并挂进 sys.modules（exe 里唯一的明文逻辑）
protect.py           运行期保护：调试器检测、资源指纹、密码放行
lapd_report_app.py   表单、交互与预览
report_export.py     PDF、PNG、TXT 和 DOCX 的渲染与导出
secure_blob.py       打包时自动生成的密文模块（不入库）
asset_manifest.py    打包时自动生成的资源指纹（不入库）
assets/              自备素材的文件名和放置说明
示例输出/            空白报告示例，开发脚本也可在此生成预览
tools/               开发自检、截图与打包脚本（pack_code / make_manifest / set_password）
打包exe.bat          一键打包：加密字节码 → 资源指纹 → PyInstaller
```

## 自备法条库与视觉资源

公开仓库提供源码和空白模板。罪名可直接输入后按 Enter，也可导入有权使用的服务器法条库，启用搜索与多选。原压缩包的法条库整理自 [EOSA WIKI](https://www.yuque.com/eosawiki/eosa/xidfk8gifgapog91)。资源路径与 JSON 示例见 [assets/README.md](assets/README.md)。

## Windows 打包

打包分三步：先把源码编译成加密字节码，再生成资源指纹，最后用 PyInstaller 打包。直接双击 `打包exe.bat` 即可，它按顺序跑完三步。

```bat
python tools\pack_code.py       :: 生成 secure_blob.py（密文）
python tools\make_manifest.py   :: 生成 asset_manifest.py（资源指纹）
python -m PyInstaller --noconfirm --clean --onefile --windowed --optimize 2 ^
  --name "洛圣都警察局报告填写器" --icon "assets\app.ico" --add-data "assets;assets" ^
  --exclude-module PySide6 --exclude-module shiboken6 --exclude-module numpy ^
  --exclude-module lapd_report_app --exclude-module report_export --exclude-module protect ^
  --collect-submodules reportlab --collect-data reportlab ^
  --collect-submodules docx --collect-data docx ^
  --collect-submodules PIL --collect-submodules xml ^
  --collect-submodules tkinter --collect-data tkinter ^
  app_entry.py
```

生成文件位于 `dist/`。依赖见 [requirements.txt](requirements.txt)。

三个 `--exclude-module` 不能省：不加的话 PyInstaller 的静态分析会把明文模块一起打进包，加密就白做了。排除之后它收集不到这些模块的依赖，所以要手动补 `--collect-submodules / --collect-data`。

## 代码加密与开发者模式

发布版把界面、渲染、保护三个模块编译成字节码后逐字节异或加密，写进 `secure_blob.py`，exe 里只剩 `boot.py` 这段解密逻辑是明文。运行时解到内存直接 `exec`，不落盘，解完立刻清掉密文，反编译工具看到的是二进制噪声。

- 加密方式：`compile(optimize=2)` → `marshal` → `XOR(SHA256 密钥流)` → base64，密钥每次打包随机生成，写在同一文件的 `SEED_PARTS` 里
- 解密的入口在 `boot.install()`，解密前先查一次调试器，有人挂着调试器连明文都不解
- 运行期保护在 `protect.py`：只有「真被挂调试器」或「内置资源被改」才弹窗，正常双击使用零打扰；后台每 8 秒复查一次，导出前再查一次
- 保护只在打包后的 exe 里生效（`sys.frozen`），源码运行一律放行，方便改代码和调试
- 原作者输对密码可以继续运行；其他人弹「安全校验」，需联系原作者

设定开发者密码（**打包对外发布前必须做一次**）：

```bat
python tools\set_password.py 你的密码
```

公开仓库里 `protect.py` 只放占位摘要，不保存任何真实口令；不设定就打不出能放行的 exe。脚本会把 `_PW_SALT` / `_PW_HASH` / `_PW_ITER`（PBKDF2-SHA256，12 万次迭代）重写一遍，之后必须重新 `pack_code.py` 再打包才生效。源码调试用 `python app_entry.py --dev` 输密码。

## 许可

原作者：[OwenSalah-sk](https://github.com/OwenSalah-sk)。源码公开，供非商业使用、二次开发和分享。使用原版或修改版均须注明原作者。禁止商业使用，完整条款见 [LICENSE](LICENSE)。
