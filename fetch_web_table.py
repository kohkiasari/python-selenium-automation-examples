import pandas as pd
import sys
import requests
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
TARGET_URL = "https://blog-tips.sekenkodqx.jp/2025/11/06/rpa-test-table-data/"  
OUTPUT_FILEPATH = SCRIPT_DIR / "Output" / "fetch_web_table.csv"
TABLE_INDEX = 0  # ページ内に複数の表がある場合、取得したい表のインデックスを指定（0から開始）

def fetch_and_save_table():
    """
    指定されたURLから表データを取得し、CSVファイルとしてローカルに保存する。

    この関数は、Webスクレイピングの基本的なエラー（通信、データ未検出、インデックス外）
    を捕捉し、システムに対して終了コードを返すことで、処理の堅牢性を確保する。

    Returns:
        int: 正常終了時は 0、エラー発生時は 1。
        
    Raises:
        IndexError: TABLE_INDEX に指定された表がページ内に存在しない場合。
    """
    try:
        # 処理開始時にディレクトリが存在しない場合は作成
        OUTPUT_FILEPATH.parent.mkdir(parents=True, exist_ok=True)

        # 指定されたURLから表データ(DataFrame)を取得
        dataframes = pd.read_html(TARGET_URL, flavor='lxml')

        # 指定されたインデックスのDataFrameを選択
        if TABLE_INDEX >= len(dataframes):
            raise IndexError(
                f"指定されたインデックス {TABLE_INDEX} の表は存在しません。 "
                f"ページ内の表の総数: {len(dataframes)}。"
            )

        # 対象のDataFrameをCSVファイルとして保存
        target_df = dataframes[TABLE_INDEX]
        target_df.to_csv(OUTPUT_FILEPATH, index=False, encoding='utf-8-sig')

        print(f"✅ データをファイル名 '{OUTPUT_FILEPATH}' として保存しました。")
        return 0
    except requests.exceptions.RequestException as e:
        # エラーメッセージを標準エラー出力へ (ログ管理の改善)
        print(f"致命的なエラー: HTTPリクエスト中に問題が発生しました: {e}", file=sys.stderr)
        return 1
    except ValueError:
        print("致命的なエラー: ページ内に表データが見つかりませんでした。", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"予期せぬエラーが発生しました。詳細: {e}", file=sys.stderr)
        return 1
    
if __name__ == "__main__":
    exit_code = fetch_and_save_table()
    print("処理を終了します。")
    sys.exit(exit_code)