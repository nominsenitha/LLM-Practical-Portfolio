
import platform

import psutil
from langchain_core.tools import tool


@tool
def system_info_tool() -> str:
    """Retrieve basic computer specifications: OS, CPU and RAM."""

    try:
        os_name = platform.system()
        os_version = platform.version()
        processor = platform.processor()
        architecture = platform.machine()

        cpu_cores = psutil.cpu_count(logical=False)
        cpu_threads = psutil.cpu_count(logical=True)

        total_ram = psutil.virtual_memory().total
        ram_gb = total_ram / (1024 ** 3)

        return (
            "Computer Specifications:\n"
            f"Operating System: {os_name}\n"
            f"OS Version: {os_version}\n"
            f"Processor: {processor}\n"
            f"Architecture: {architecture}\n"
            f"Physical CPU Cores: {cpu_cores}\n"
            f"Logical CPU Threads: {cpu_threads}\n"
            f"Total RAM: {ram_gb:.2f} GB"
        )

    except Exception as error:
        return f"System information error: {error}"


if __name__ == "__main__":
    result = system_info_tool.invoke({})
    print(result)
