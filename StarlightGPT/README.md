# 星辉之龙 · GPT

《杀戮尖塔 2》独立角色开发分支。当前为机制原型，尚不能安装到 Steam。

- 浏览器打开 StarlightGPT.html 试打。运行 `node test.cjs` 回归测试网页机制。
- `dotnet build Core/Core.csproj` 构建纯 C# 规则库。每场每人创建 Combat，每回合 BeginTurn。扣费成功后每张牌调用一次 Resolve，按 repeats 次数结算返回的单次伤害或格挡。龙化由宿主检查剩余能量后调用 Transform。
- 星爪、翼盾、观星、吐息依次对应 Claw、Wing、Stargaze、Breath。每张牌基础值分别为 6、5、3、9。同名牌每用一次提高 2，最多提高 6。观星每次结算另给 1 星辉。每回合首次切换攻防获得 1 星辉，花 4 星辉开启本回合双重结算。
- 美术沿用银白长发、淡紫眼睛、白角、尖耳、淡紫龙翼与鳞尾、白紫长裙和结饰。首批只生成技能插画，暂不生成角色脸。

## 本地卡图

启动本机 ComfyUI 默认端口 8188，运行 `python Art/cards.py` 列出模型并检查节点。确认模型是标准 SDXL 大模型后执行 `python Art/cards.py --model "实际文件名.safetensors" --queue`。脚本仅检查名称和节点存在性，无法自动判断模型架构。四张无字插画输出到 ComfyUI 的 output/StarlightGPT。尺寸暂定，需按实际游戏模板裁切。模型、游戏文件和本地配置不入库。

## 下一步

核对 Steam 本机版本和可用 Mod 接口，注册独立角色与初始遗物，接入四张牌，验证实战、存读档和多人隔离。网页测试不覆盖 C# 或游戏端。
