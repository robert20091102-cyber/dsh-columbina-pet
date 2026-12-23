# 音源與授權

作曲、編排、合成程式均為本案新作。成品只含下列來源：

| 來源 | 用途 | 授權 |
|---|---|---|
| 自製合成（`engine/core.py`） | 錶針、木條、低木敲擊、竹筒、金屬片、車殼、壓機、車床、悶撥、低阮、玻璃、閉管、瓶口氣流、窗格刷音、框鼓、輪軌、所有空間殘響 | 本案原創，無外部取樣 |
| FluidR3 GM（Frank Wen，2000–2002、2008；Ubuntu 套件 `fluid-soundfont-gm`） | 尼龍吉他、卡林巴、馬林巴、尺八 | MIT |
| MuseScore General Full 0.2（S. Christian Collins 等；Ubuntu 套件 `musescore-general-soundfont`） | 原音貝斯、弓弦、撥奏弦、單簧管、低音管、英國管、法國號、長笛、陶笛、豎琴、馬林巴、鐵琴、箏、提琴 | MIT；其中部分取樣為 CC0／公有領域（VSCO 2 CE、VCSL） |

MIT 要求在「散布音源本身的副本或主要部分」時附上授權文字；遊戲只含渲染後的音樂，仍建議在製作名單保留下行：

> Contains sounds rendered from FluidR3 GM (© 2000–2002, 2008 Frank Wen) and MuseScore General (© 2018–2021 S. Christian Collins et al.), MIT License.

以上根據套件內附的授權聲明整理，不是法律意見。音源檔本身沒有放進本目錄。

未使用任何人聲、合唱、語音、呼吸、人群、槍聲、警報類音色；`engine/core.py` 與 `score/` 可逐一核對所有音色編號。
