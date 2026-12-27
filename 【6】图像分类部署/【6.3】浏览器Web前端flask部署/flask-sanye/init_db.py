# -*- coding: utf-8 -*-
"""独立数据库初始化脚本（不导入 app.py / PyTorch 模型）。

用法：
  python init_db.py                                   # 读取 config.py / .env 中的 DATABASE_URL（默认 SQLite）
  python init_db.py --db sqlite:///sanyeqing.db       # 显式指定数据库 URI
  python init_db.py --db mysql+pymysql://user:pass@localhost:3306/sanye_qing?charset=utf8mb4

说明：
  - 使用 SQLAlchemy Core 幂等建表（checkfirst=True），不会覆盖或清空已有数据。
  - 覆盖 model/{users,photos,ecode}.py 反射所需的全部 3 张表：users / photos / ecode。
"""
import argparse
import sys
from pathlib import Path

from sqlalchemy import (
    Column,
    Integer,
    MetaData,
    String,
    Table,
    Text,
    create_engine,
    inspect,
)

BASE_DIR = Path(__file__).resolve().parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def build_metadata() -> MetaData:
    metadata = MetaData()

    Table(
        "users",
        metadata,
        Column("userid", Integer, primary_key=True, autoincrement=True),
        Column("username", String(100), unique=True, nullable=False),
        Column("password", String(255), nullable=False),
        Column("nickname", String(100), nullable=True),
        Column("avatar", String(100), nullable=True),
        Column("role", String(20), nullable=False, server_default="user"),
        Column("introduce", Text, nullable=True),
        Column("createtime", String(32), nullable=True),
        Column("updatetime", String(32), nullable=True),
    )

    Table(
        "photos",
        metadata,
        Column("photos_id", Integer, primary_key=True, autoincrement=True),
        Column("photos_userid", Integer, nullable=False),
        Column("photos_type", String(64), nullable=False),
        Column("photos_name", String(255), nullable=False),
        Column("photos_hide", Integer, nullable=False, server_default="0"),
        Column("createtime", String(32), nullable=True),
    )

    Table(
        "ecode",
        metadata,
        Column("id", Integer, primary_key=True, autoincrement=True),
        Column("email", String(100), nullable=False),
        Column("code", String(32), nullable=False),
    )

    return metadata


def ensure_sqlite_parent(db_uri: str) -> None:
    prefix = "sqlite:///"
    if not db_uri.startswith(prefix):
        return
    raw_path = db_uri[len(prefix):].split("?", 1)[0]
    if not raw_path or raw_path == ":memory:":
        return
    target = Path(raw_path)
    if not target.is_absolute():
        target = BASE_DIR / target
    target.parent.mkdir(parents=True, exist_ok=True)


def init_database(db_uri: str) -> list:
    ensure_sqlite_parent(db_uri)
    engine = create_engine(db_uri, future=True)
    metadata = build_metadata()
    metadata.create_all(engine, checkfirst=True)
    tables = sorted(inspect(engine).get_table_names())
    engine.dispose()
    return tables


def main() -> int:
    parser = argparse.ArgumentParser(description="初始化 flask-sanye 数据库表（users / photos / ecode）")
    parser.add_argument("--db", default=None, help="可选：覆盖 DATABASE_URL / config.py 中的数据库 URI")
    args = parser.parse_args()

    if args.db:
        db_uri = args.db.strip()
    else:
        import config
        db_uri = config.SQLALCHEMY_DATABASE_URI

    # 若使用相对 sqlite:///xxx.db，提示实际路径，避免与 Flask-SQLAlchemy instance/ 目录混淆
    display_uri = db_uri
    if "@" in display_uri and "://" in display_uri:
        scheme, rest = display_uri.split("://", 1)
        _, host_part = rest.rsplit("@", 1)
        display_uri = f"{scheme}://***@{host_part}"

    print(f"正在初始化数据库: {display_uri}")
    tables = init_database(db_uri)
    print(f"初始化完成，当前数据表 ({len(tables)}): {', '.join(tables)}")
    if db_uri.startswith("sqlite:///") and not Path(db_uri[len("sqlite:///"):]).is_absolute():
        print("提示：若 Flask-SQLAlchemy 3.x 将相对 SQLite 文件解析到 instance/ 下，可将 .env 中 DATABASE_URL 设为绝对路径或 sqlite:///instance/sanyeqing.db。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
