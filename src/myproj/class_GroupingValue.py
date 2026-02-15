import numpy as np
import pandas as pd

class GroupingValue():
    def __init__(self, logger, grouping_def_): 
        self._logger=logger
        self._grouping_def_ = grouping_def_

    def get_sample_grouping_def_(self): 
        try: 
            ret_dict_num = {0.2:"GRP01", 0.95:"GRP02", 1.0:"GRP03"}
            ret_dict_cat = {
                "A":"GRP01", 
                "B":"GRP01", 
                "C":"GRP01", 
                "D":"GRP02", 
                "E":"GRP02", 
                "F":"GRP03"
            }
            return ret_dict_cat, ret_dict_num
                
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 

    def grouping_num(self, in_num, is_debug=False):
        try: 
            thresholds = [k for k, v in self._grouping_def_.items()]
            
            lt_thrshld_list = [k for k, v in self._grouping_def_.items() if in_num <= k]
            
            if len(lt_thrshld_list) > 0: 
                matched_threshold = min(lt_thrshld_list)
                ret_val = self._grouping_def_[matched_threshold]
            else: 
                matched_threshold = None
                ret_val = "other"
            
            if is_debug:
                return ret_val, matched_threshold, in_num
            else: 
                return ret_val
        except Exception as e: 
            print(in_num)
            self._logger.error(e, exc_info=True)
            raise
            

    def grouping_cat(self, in_cat, is_debug=False):
        try: 
            if in_cat in [s for s in self._grouping_def_.keys()]: 
                ret_val = self._grouping_def_[in_cat]
            else: 
                ret_val = "other"
            
            if is_debug:
                return ret_val, in_cat
            else: 
                return ret_val
        
        except Exception as e: 
            print(in_cat)
            self._logger.error(e, exc_info=True)
            raise
