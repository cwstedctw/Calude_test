"""
下載MOT17數據集腳本
"""
import os
import urllib.request
import zipfile
from pathlib import Path
from tqdm import tqdm


class DownloadProgressBar(tqdm):
    """下載進度條"""

    def update_to(self, b=1, bsize=1, tsize=None):
        if tsize is not None:
            self.total = tsize
        self.update(b * bsize - self.n)


def download_mot17(data_root: str = "data/mot17"):
    """
    下載MOT17數據集

    參數:
        data_root: 數據根目錄
    """
    data_path = Path(data_root)
    data_path.mkdir(parents=True, exist_ok=True)

    # MOT17下載URL
    url = "https://motchallenge.net/data/MOT17.zip"

    print("=" * 60)
    print("MOT17 數據集下載工具")
    print("=" * 60)
    print(f"\n下載地址: {url}")
    print(f"保存目錄: {data_path.absolute()}\n")

    # 下載文件
    zip_path = data_path / "MOT17.zip"

    if zip_path.exists():
        print(f"文件已存在: {zip_path}")
        response = input("是否重新下載? (y/n): ")
        if response.lower() != 'y':
            print("跳過下載")
            return

    print("開始下載...")
    try:
        with DownloadProgressBar(
            unit='B',
            unit_scale=True,
            miniters=1,
            desc="MOT17.zip"
        ) as t:
            urllib.request.urlretrieve(
                url,
                filename=zip_path,
                reporthook=t.update_to
            )

        print("\n下載完成!")

        # 解壓文件
        print("開始解壓...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(data_path)

        print("解壓完成!")

        # 刪除zip文件
        response = input("\n是否刪除壓縮包? (y/n): ")
        if response.lower() == 'y':
            os.remove(zip_path)
            print("壓縮包已刪除")

        print("\n" + "=" * 60)
        print("MOT17 數據集準備完成!")
        print("=" * 60)

    except Exception as e:
        print(f"\n錯誤: {e}")
        print("\n請手動下載數據集:")
        print(f"1. 訪問: {url}")
        print(f"2. 將文件解壓到: {data_path.absolute()}")


if __name__ == "__main__":
    download_mot17()
