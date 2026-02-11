import os
import aiosqlite
from typing import List, Dict, Any


class DBHelper:
    # 获取当前文件的目录，然后返回上一级目录，再拼接 db 文件名
    _current_dir = os.path.dirname(os.path.abspath(__file__))
    _parent_dir = os.path.dirname(_current_dir)  # 获取上级目录
    _db_path = os.path.join(_parent_dir, "database.db")  # 拼接路径

    @classmethod
    async def _get_connection(cls) -> aiosqlite.Connection:
        """获取数据库连接"""
        conn = await aiosqlite.connect(cls._db_path)
        conn.row_factory = aiosqlite.Row  # 使返回的行像字典一样可访问
        return conn

    @classmethod
    async def execute(cls, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
        """
        通过sql查询结果
        :param sql: SQL
        :param params: 条件参数
        :return: 包含行的列表，每行是一个字典
        """
        async with aiosqlite.connect(cls._db_path) as conn:
            conn.row_factory = aiosqlite.Row
            try:
                async with conn.cursor() as cursor:
                    await cursor.execute(sql, params)
                    await conn.commit()

                    # 如果是 INSERT 语句，返回自增 ID
                    if sql.strip().upper().startswith('INSERT'):
                        last_row_id = cursor.lastrowid
                        # 返回包含自增 ID 的结果
                        return [{"last_row_id": last_row_id}]

                    rows = await cursor.fetchall()
                    return [dict(row) for row in rows]
            except aiosqlite.Error as e:
                await conn.rollback()
                raise e
# import datetime
# from typing import List, Dict, Any
#
# import aiomysql
#
#
# class DBHelper:
#     # MySQL 连接配置
#     _mysql_config = {
#         "host": "localhost",
#         "port": 3306,
#         "user": "root",
#         "password": "abc123",
#         "db": "ai_report",
#         "charset": "utf8mb4",
#     }
#
#     @classmethod
#     async def _get_connection(cls) -> aiomysql.Connection:
#         """获取数据库连接"""
#         conn = await aiomysql.connect(**cls._mysql_config)
#         return conn
#
#     @classmethod
#     def _format_row_datetime(cls, row: Dict) -> Dict:
#         """格式化行中的datetime字段"""
#         formatted_row = {}
#         for key, value in row.items():
#             # 处理datetime对象
#             if isinstance(value, datetime.datetime):
#                 formatted_row[key] = value.strftime("%Y-%m-%d %H:%M:%S")
#             # 处理datetime.date对象
#             elif isinstance(value, datetime.date):
#                 formatted_row[key] = value.strftime("%Y-%m-%d")
#             # 处理包含T的字符串
#             elif isinstance(value, str) and 'T' in value and len(value) >= 19:
#                 try:
#                     # 如果是ISO格式字符串，替换T为空格
#                     if value[10] == 'T' and value.count('-') >= 2:
#                         formatted_row[key] = f"{value[:10]} {value[11:19]}"
#                     else:
#                         formatted_row[key] = value
#                 except:
#                     formatted_row[key] = value
#             else:
#                 formatted_row[key] = value
#         return formatted_row
#
#     @classmethod
#     async def execute(cls, sql: str, params: tuple = ()) -> List[Dict[str, Any]]:
#         """
#         通过sql查询结果
#         :param sql: SQL
#         :param params: 条件参数
#         :return: 包含行的列表，每行是一个字典
#         """
#         sql = sql.replace('?', '%s')
#
#         conn = await cls._get_connection()
#         try:
#             async with conn.cursor(aiomysql.DictCursor) as cursor:
#                 await cursor.execute(sql, params)
#
#                 # 如果是 INSERT 语句，返回自增 ID
#                 if sql.strip().upper().startswith('INSERT'):
#                     last_row_id = cursor.lastrowid
#                     await conn.commit()
#                     conn.close()
#                     # 返回包含自增 ID 的结果
#                     return [{"last_row_id": last_row_id}]
#
#                 rows = await cursor.fetchall()
#                 await conn.commit()
#                 conn.close()
#
#                 # 格式化所有行中的datetime字段
#                 return [cls._format_row_datetime(row) for row in rows]
#         except Exception as e:
#             await conn.rollback()
#             conn.close()
#             raise e