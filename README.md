# Cloudy Multi 官方插件源

[Cloudy Multi](https://github.com/ysq-06/Cloudy-Multi) 的官方插件目录索引源。本仓库**仅收录插件仓库地址与基础信息**，不托管插件代码或压缩包；客户端会自动解析对应仓库的最新 Release 进行下载与安装。

Cloudy Multi 客户端默认已接入本插件源，打开「设置 › 插件 › 插件市场」即可浏览并安装下列插件。

## 已收录的插件

每个插件对应 [`plugins/`](plugins) 下的一个 JSON 文件：

| 插件 | ID | 仓库 |
|---|---|---|
| 网易云音乐（上游官方） | `netease` | [nya-owo/cloudy-netease](https://github.com/nya-owo/cloudy-netease) |
| QQ 音乐 | `qq` | [ysq-06/cloudy-plugin-qq](https://github.com/ysq-06/cloudy-plugin-qq) |
| 酷狗音乐 | `kugou` | [ysq-06/cloudy-plugin-kugou](https://github.com/ysq-06/cloudy-plugin-kugou) |
| 波点音乐 | `bodian` | [ysq-06/cloudy-plugin-bodian](https://github.com/ysq-06/cloudy-plugin-bodian) |
| 飞牛音乐 | `fnos` | [ysq-06/cloudy-plugin-fnos](https://github.com/ysq-06/cloudy-plugin-fnos) |
| 映幕 · Wallpaper Engine | `community.wallpaper-engine` | [ysq-06/cloudy-plugin-wallpaper-engine](https://github.com/ysq-06/cloudy-plugin-wallpaper-engine) |

## 给 Cloudy Multi 读取的索引地址

合并到 `main` 后，GitHub Actions 会自动校验所有条目并生成 `index.json`，发布在固定地址：

```text
https://github.com/ysq-06/cloudy-plugins/releases/download/index/index.json
```

### 国内 Gitee 镜像源

无法稳定访问 GitHub 的用户可直接使用 Gitee 镜像源（客户端在 GitHub 源超时或失败时也会自动回退到此地址）：

```text
https://gitee.com/shuoqi628/cloudy-plugins/releases/download/index/index.json
```

镜像仓库：[shuoqi628/cloudy-plugins](https://gitee.com/shuoqi628/cloudy-plugins)

## 提交你的插件

1. 在你的公开 GitHub 仓库中发布一个 Release。Release 附件放一个 `.zip`（最外层或唯一子文件夹内需包含 `plugin.json` 及其 `main` 指定的 JS 文件）；不放 zip 时会回退读取 Release 源码。
2. Fork 本仓库，在 `plugins/` 下新建 `<插件 id>.json`：

   ```json
   {
     "id": "example",
     "name": "示例插件",
     "description": "一句话说明这个插件能做什么。",
     "author": "你的 GitHub 用户名",
     "repo": "你的用户名/你的插件仓库"
   }
   ```

3. 提交 Pull Request，并在上面的表格中补充一行。CI 校验通过后，维护者会审查并合并。

| 字段 | 说明 |
|---|---|
| `id` | 与插件 `plugin.json` 的 `id` 一致，也是文件名（小写字母、数字、`.`、`-`、`_`，字母或数字开头） |
| `name` | 显示名称，40 个字符以内 |
| `description` | 一句话简介，120 个字符以内 |
| `author` | 作者 |
| `repo` | GitHub 仓库，格式为 `owner/name` |

版本号无需写在这里：客户端安装时会直接读取目标仓库的最新 Release。

## 本地检查

```bash
python scripts/check.py --offline           # 只检查条目格式
python scripts/check.py --index index.json  # 检查条目并联网校验最新 Release
```

## 声明与许可证

- 本目录仅提供开源插件仓库索引，插件代码与许可由各仓库作者自行维护与负责。
- 仓库索引元数据按 [MIT 许可证](LICENSE) 发布；第三方插件许可证以各自仓库为准。
