from utils.db_helper import DBHelper


async def run():
    sql = "insert into report_type (id, name) values (1, '周报');"
    await DBHelper.execute(sql)
    sql = "insert into report_type (id, name) values (2, '月报');"
    await DBHelper.execute(sql)
    sql = "insert into report_type (id, name) values (3, '季度总结');"
    await DBHelper.execute(sql)
    sql = "insert into report_type (id, name) values (4, '年中述职');"
    await DBHelper.execute(sql)
    sql = "insert into report_type (id, name) values (5, '年终总结');"
    await DBHelper.execute(sql)
    sql = "insert into report_type (id, name) values (6, '晋升材料');"
    await DBHelper.execute(sql)

    sql = "insert into report_style (id, name) values (1, '专业正式');"
    await DBHelper.execute(sql)
    sql = "insert into report_style (id, name) values (2, '自信有力');"
    await DBHelper.execute(sql)
    sql = "insert into report_style (id, name) values (3, '客观简洁');"
    await DBHelper.execute(sql)


if __name__ == '__main__':
    import asyncio

    asyncio.run(run())
