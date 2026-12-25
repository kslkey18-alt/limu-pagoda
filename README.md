# 立木

一座应县木塔式的八角木塔，由 99,974 个构件拼成，全部用代码建模，在一台安卓手机上建模、渲染、配乐、剪辑。

## 直接能看的

- **[在线打开](https://kslkey18-alt.github.io/limu-pagoda/)**，或下载 `web/index.html`：可拆的 3D 模型，单文件，下载后用浏览器打开就能看，不用联网。
- `pc/limu.blend`：Blender 工程（4.3.2 生成），含 14 台机位和逐帧光照，默认 EEVEE，可切 Cycles。没有云海、字幕和配乐；没在电脑上测试过。

## 目录

| 目录 | 内容 |
|---|---|
| `model/` | Python + numpy 建模 |
| `rt/` | 自写的 C++ / Vulkan 光线追踪渲染器 |
| `film/` | 分镜、装配时间表、合成与字幕 |
| `music/` | 配乐与音效 |
| `web/` | 网页模型（原生 WebGL2）的源码与成品 |
| `index.html`、`intro/` | 网页的开场：木塔先散成零件，往下滑再一件件搭回去 |
| `pc/` | 生成 Blender 工程的脚本 |
| `cover/` | 封面 |

## 重建

- 模型：`model/build.py` → `model/pack.py` → `model/fix_roof.py`（必跑）
- 网页：`web/lod.py` → `web/prep.py` → `bake 160 2560 7` → `bake 200 2560 7 mask` → `web/pack_web.py` → `web/build.sh`
- Blender 工程：`pc/prep_geo.py` → `pc/dump_env.py` 与 `envbake` → `pc/prep_anim.py` → `blender -b --factory-startup -P build.py -- limu.blend`

开场标题的字体是思源宋体（Noto Serif CJK SC）的子集，按 SIL OFL 1.1 授权，全文见 `intro/OFL.txt`。

脚本里写的是原机器上的绝对路径（`/data/user/0/cc.codroid/files/home/workspace/limu/`），换机器要先改掉。配乐还需要 GeneralUser GS 音色库，仓库里没有附带。渲染出的画面和成片也不在仓库里。
