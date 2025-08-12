import re
import os
import sys

# 所有的create table都写入这个文件
global_create_table_file_path = '/path/to/create-table-file-path'


def process_create_table(sql):
    pattern = r'\s*enable\s*row\s*movement\s*'
    updated_sql = re.sub(pattern, '', sql, flags=re.IGNORECASE)

    pattern = r'\s*distribute\s*by\s*hash\s*'
    updated_sql = re.sub(pattern, '  DISTRIBUTED BY', updated_sql, flags=re.IGNORECASE)

    pattern = r'\s*distribute\s*by\s*roundrobin\s*'
    updated_sql = re.sub(pattern, '  DISTRIBUTED RANDOMLY', updated_sql, flags=re.IGNORECASE)

    pattern = r'\s*distribute\s*by\s*replication\s*'
    updated_sql = re.sub(pattern, ' DISTRIBUTED REPLICATED', updated_sql, flags=re.IGNORECASE)

    pattern = r'\s*compression\s*=\s*(LOW|MIDDLE|HIGH|yes|no)\s*'
    updated_sql = re.sub(pattern, ' compresstype=zstd, appendonly=true', updated_sql, flags=re.IGNORECASE)

    pattern = r'\s*colversion\s*=\s*\d+(\.\d+)?(\s*,\s*\d+(\.\d+)?)*\s*'
    updated_sql = re.sub(pattern, ' compresslevel=1', updated_sql, flags=re.IGNORECASE)

    pattern = r'\s*values\s*less\s*than\s*'
    updated_sql = re.sub(pattern, ' end', updated_sql, flags=re.IGNORECASE)

    pattern = r',\s*enable_delta\s*=\s*(false|true)\s*,'
    updated_sql = re.sub(pattern, ',', updated_sql, flags=re.IGNORECASE)
    pattern = r',\s*enable_delta\s*=\s*(false|true)\s*'
    updated_sql = re.sub(pattern, '', updated_sql, flags=re.IGNORECASE)
    pattern = r'\s*enable_delta\s*=\s*(false|true)\s*,'
    updated_sql = re.sub(pattern, '', updated_sql, flags=re.IGNORECASE)

    return updated_sql

if __name__ == '__main__':
    arguments = sys.argv

    source_file = arguments[1]  # 第一个参数，源文件
    global_create_table_file_path = arguments[2]  # 第二个参数，目标文件

    with open(source_file, 'r', encoding='utf-8') as f:
        sql_content = f.read()

    # sql_content以;切分
    sql_statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]

    for statement in sql_statements:
        if statement.startswith('--'):
            continue

        pattern = r'^\s*create\s+table\s+'
        # 是否有create table
        if re.match(pattern, statement, re.IGNORECASE):
            statement = process_create_table(statement)

            os.makedirs(os.path.dirname(global_create_table_file_path), exist_ok=True)

            with open(global_create_table_file_path, 'a', encoding='utf-8') as f:
                f.write(statement + ';' + '\n\n')



