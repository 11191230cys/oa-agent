import time
from typing import Any
from langchain_core.tools import BaseTool, ToolException
import structlog

logger = structlog.get_logger()


class BaseAgentTool(BaseTool):
    """所有Agent工具的基类，统一日志、异常处理、耗时统计"""

    def _run(self, **kwargs) -> Any:
        tool_name = self.name
        start = time.time()
        logger.info("tool.start", tool=tool_name, args=kwargs)

        try:
            result = self.execute(**kwargs)
            elapsed = time.time() - start
            logger.info("tool.success", tool=tool_name, elapsed=round(elapsed, 3))
            return result
        except ToolException:
            raise
        except Exception as e:
            elapsed = time.time() - start
            logger.error("tool.failed", tool=tool_name, error=str(e), elapsed=round(elapsed, 3))
            raise ToolException(f"工具 {tool_name} 执行失败: {str(e)}") from e

    def execute(self, **kwargs) -> Any:
        """子类实现具体逻辑"""
        raise NotImplementedError
