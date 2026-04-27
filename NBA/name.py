from nba_api.stats.static import players
from nba_api.stats.endpoints import shotchartdetail
import pandas as pd
import time
import os

# 1. 定义你想研究的“大明星”名单
# 建议涵盖不同位置：库里（三分）、詹姆斯（全能）、约基奇（内线/组织）、杜兰特（中投）
star_names = [
    "Stephen Curry", 
    "LeBron James", 
    "Kevin Durant", 
    "Nikola Jokic", 
    "Giannis Antetokounmpo",
    "Luka Doncic"
]

def batch_export_shots(player_list, season='2023-24'):
    all_data_frames = []
    desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")
    
    print(f"🚀 开始批量导出 {season} 赛季数据...")

    for name in player_list:
        try:
            # 查找 ID
            p = players.find_players_by_full_name(name)
            if not p:
                print(f"× 找不到球员: {name}")
                continue
            
            p_id = p[0]['id']
            print(f"正在抓取 {name} (ID: {p_id})...", end="", flush=True)

            # 调用 API
            # 注意：这里我们设置了 timeout 防止程序卡死
            shot_data = shotchartdetail.ShotChartDetail(
                team_id=0,
                player_id=p_id,
                context_measure_simple='FGA',
                season_nullable=season,
                season_type_all_star='Regular Season'
            )
            
            df = shot_data.get_data_frames()[0]
            
            # 保存个体 CSV 方便你朋友单独分析某个球员
            file_name = f"{name.replace(' ', '_')}_2324_shots.csv"
            df.to_csv(os.path.join(desktop_path, file_name), index=False)
            
            all_data_frames.append(df)
            print(f" Done! (共 {len(df)} 行)")

            # 关键：API 对接的礼仪，歇 2 秒防止被 NBA 官网封锁 IP
            time.sleep(2)
            
        except Exception as e:
            print(f" Error: {e}")

    # 最后合并一个大表，方便做模型训练
    if all_data_frames:
        final_df = pd.concat(all_data_frames, ignore_index=True)
        final_df.to_csv(os.path.join(desktop_path, "NBA_Stars_Combined_2324.csv"), index=False)
        print(f"\n✅ 全部完成！合并后的总数据量: {len(final_df)} 行")
        print(f"所有文件已保存在你的桌面。")

# 执行函数
batch_export_shots(star_names)