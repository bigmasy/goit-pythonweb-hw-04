import asyncio
import argparse
import logging
from aiopath import AsyncPath
import aiofiles
import time

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("sort.log"),
        logging.StreamHandler()
    ]
)

async def copy_file(file_path: AsyncPath, output_dir: AsyncPath):
    try:
        ext = file_path.suffix.lower()
        if not ext:
            ext_folder = 'no_extension'
        else:
            ext_folder = ext[1:]

        target_dir = output_dir / ext_folder
        
        await target_dir.mkdir(exist_ok=True, parents=True)
        
        target_path = target_dir / file_path.name

        async with aiofiles.open(file_path, 'rb') as f_in:
            content = await f_in.read()
        async with aiofiles.open(target_path, 'wb') as f_out:
            await f_out.write(content)
            
        logging.info(f"Скопійовано: {file_path} -> {target_path}")

    except Exception as e:
        logging.error(f"Не вдалося скопіювати {file_path}: {e}")

async def read_folder(source_dir: AsyncPath, output_dir: AsyncPath):
    logging.info(f"Сканування папки: {source_dir}...")
    tasks = []
    try:
        async for item in source_dir.rglob('*'):
            if await item.is_file():
                tasks.append(asyncio.create_task(copy_file(item, output_dir)))
    
    except Exception as e:
        logging.error(f"Помилка читання папки {source_dir}: {e}")
        return

    if not tasks:
        logging.warning(f"У папці {source_dir} не знайдено файлів.")
        return

    logging.info(f"Знайдено {len(tasks)} файлів. Початок асинхронного копіювання...")
    
    await asyncio.gather(*tasks)

async def main():
    parser = argparse.ArgumentParser(description="Асинхронне сортування файлів.")
    
    parser.add_argument(
        "-s", "--source", 
        type=str, 
        required=True, 
        help="Вихідна папка для сортування"
    )
    parser.add_argument(
        "-o", "--output", 
        type=str, 
        default="dist", 
        help="Папка призначення (за замовчуванням: 'dist')"
    )
    
    args = parser.parse_args()

    source_path = AsyncPath(args.source)
    output_path = AsyncPath(args.output)

    if not await source_path.is_dir():
        logging.error(f"Папка не існує: {source_path}")
        return

    await output_path.mkdir(exist_ok=True, parents=True)

    start_time = time.time()
    
    await read_folder(source_path, output_path)
    
    end_time = time.time()
    logging.info(f"Сортування завершено за {end_time - start_time:.2f} секунд.")

if __name__ == "__main__":
    asyncio.run(main())