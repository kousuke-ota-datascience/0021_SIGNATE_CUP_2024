import numpy as np
import pandas as pd

class DataConverter(): 
    def __init__(self, logger):
        self._logger=logger

    def get_sample_dtype_def(self): 
        dtype_def ={
            "int64": ["Marital_Status", "Occupation"], 
            "float64": ["Purchase"], 
            "datetime64": ["hogehoge"]
        }
    
    def convert_dtype_with_dtype_def(self, df_in, dtype_def): 
        try: 
            for clnm in df_in.columns: 
                df_in[clnm] = df_in[clnm].astype("str")
            
            for dtype, clnms in dtype_def.items(): 
                if dtype == "datetime64":
                    for clnm in clnms: 
                        df_in[clnm] = pd.to_datetime(df_in[clnm])
                else: 
                    for clnm in clnms: 
                        df_in[clnm] = df_in[clnm].astype(dtype)
        except Exception as e: 
            print(dtype, clnm)
            self._logger.error(e, exc_info=True)
            raise

    def invert_dict_key_value(self, in_dict, value_type="list"): 
        try: 
            if value_type=="str":
                ## key に対して Value　が string であるようなdictionary に対して、 key と Value を反転させる
                grp_val_unique = pd.Series([v for k, v in in_dict.items()]).unique()
                
                rev_dict = {}
                for grp_val in grp_val_unique: 
                    rev_dict[grp_val] = [k for k, v in in_dict.items() if v==grp_val]
            elif value_type=="list":
                ## key に対して Value　が list であるようなdictionary に対して、 key と Value を反転させる
                grp_val_unique = []
                for k, v in in_dict.items(): 
                    grp_val_unique.extend(pd.Series(v).unique().tolist())
                grp_val_unique = pd.Series(grp_val_unique).unique()
                
                rev_dict = {}
                for grp_val in grp_val_unique: 
                    rev_dict[grp_val] = [k for k, v in in_dict.items() if grp_val in v]
            else: 
                print("value_type must be \"str\" or \"list\"!")
            return rev_dict
        except Exception as e: 
            print(grp_val)
            self._logger.error(e, exc_info=True)
            raise
