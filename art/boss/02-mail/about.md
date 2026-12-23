# 02 斗篷女｜斷郵高架・風廊轉運庭

全圖 A → B（或 B2）→ C → D → 首領房，縱深 316 m。這一份同時是後面場地的美術與品質基準。

- **模擬戰**：只載入 `mail_Room.glb` ＋ `mail_Seal.glb`（南門封口件）。房間自帶外景。
- **連戰**：載入房間與 D，`Pivot_SouthFlap` 倒平後就是來路；不要放 `mail_Seal.glb`。
- **低血量**：另疊 `mail_Curtain.glb`（略暗的窗簾背板），荊棘附著點是 `Thorn_1`～`Thorn_6`。
- **任務物**：都在 `Story` 群組，整組隱藏後地面、牆面都是完整的。
- **車窗倒影**：車窗材質叫 `Mirror`，只映淡天光，換掉這個材質就能放真正的倒影。
- 預覽在 `preview/`。Rin、Bastion、Vesper、Iris 等是專案既有角色；斗篷女沒有素材，用深色懸浮替身代測。

## 檢查結果

- 指定鏡頭（東南矮箱朝西北，`room_reverse.jpg`）：懸浮替身和離身鐮刀都落在天光前，兩者之間有空隙，輪廓分得開。
- `compare_640.jpg`：同鏡位的正常光與中性光，縮成 640×360 的彩色和灰階。
- 已用算圖確認：翻板車閘放平、西南便門全開、任務物隱藏、封口件與窗簾件疊上後都沒有破洞。

## 重建

```
export PYTHONPATH=<bpy 5.x、pillow、numpy、scipy> CJK_FONT=<思源黑體或 Noto Sans CJK>
python3 build.py Room|Seal|Curtain|A|B|B2|C|D
python3 ../lib/verify.py . Room A B B2 C D
python3 render.py Room|Sim|A|B|B2|C|D|Whole|WholeB2 [視角]
python3 ../lib/report.py . --off "Room=0,0 D=17,44 C=6,62 B=8,134 B2=8,134 A=12,230"
```
