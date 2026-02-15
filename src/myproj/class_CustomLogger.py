from logging import getLogger, FileHandler, Formatter # 途中で誤ってloggingを汚さないように個別にimport
from logging import DEBUG, INFO, WARNING, ERROR, CRITICAL 

class CustomLogger(): 
    def __init__(self, 
                 logger_name, 
                 file_handler_path, 
                 logger_level="INFO", 
                 fmt_str="%(asctime)s, %(levelname)s, %(filename)s, %(name)s, %(funcName)s, %(lineno)s, %(message)s"): 

        ## ロガークラスのインスタンス化
        self._logger=getLogger(logger_name)
        if logger_level=="DEBUG": 
            self._logger.setLevel(DEBUG)
        elif logger_level=="INFO": 
            self._logger.setLevel(INFO)
        elif logger_level=="WARNING": 
            self._logger.setLevel(WARNING)
        else : 
            self._logger.setLevel(ERROR)

        ## ログファイルハンドラーの定義。出力先の定義
        handler=FileHandler(file_handler_path)
        self._logger.addHandler(handler)

        ## ログファイルフォーマットの定義
        handler.setFormatter(Formatter(fmt_str))

    def get_logger(self): 
        return self._logger
