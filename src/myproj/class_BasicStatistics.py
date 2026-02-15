import numpy as np
import pandas as pd

class BasicStatistics(): 
    def __init__(self, logger):
        self._logger=logger


    def get_unique_and_null_count(self, df_in): 
        try: 
            unq_ ={}
            for i1, clnm in enumerate(df_in.columns): 
                i1
                unq_[(i1, clnm)] = pd.DataFrame(
                    [
                        {
                            "null_count": df_in[clnm].isna().sum(), 
                            "null_ratio": df_in[clnm].isna().sum()/len(df_in), 
                            "unique": len(df_in.groupby(clnm).count())
                        }
                    ]
                )
            
            return pd.concat(unq_)
            
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 


    def get_unique_value_count(self, df_in, is_object_only=True): 
        try: 
            clnms_orig = pd.Series(df_in.columns)
            cond_raw = df_in.dtypes == "object"
            cond_idx = pd.Series({i1: is_obj for i1, (clnm, is_obj)  in enumerate(cond_raw.items())})
            if is_object_only: 
                clnms_iter = clnms_orig[cond_idx]
            else: 
                clnms_iter = clnms_orig
    
            df_value_COUNT_ ={}
            for i1, clnm in clnms_iter.items():
                df_tmp = df_in.reset_index().groupby([clnm]).count().loc[:, ["index"]].reset_index()
                df_tmp.columns =["value", "COUNT"]
                
                df_value_COUNT_[(i1, clnm)] = df_tmp.sort_values(["COUNT"], ascending=[False]).reset_index(drop=True).rename(index = lambda s:s+1)
    
            df_value_COUNT = pd.concat(df_value_COUNT_).reset_index().rename(columns={"level_0":"column_id", "level_1":"column", "level_2":"seq"})
    
            return df_value_COUNT.sort_values(["column_id", "COUNT"], ascending=[True, False]).reset_index(drop=True)
            
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 


    def get_and_shape_unique_value_count(self, df_in, max_seq=50): 
        try: 
            df_unique = self.get_unique_value_count(df_in)
        
            unique_values_top50_ = {}
            for grpby_val, df_unique_sub in df_unique.groupby(["column_id", "column"]): 
                unique_values_top50_[grpby_val] = pd.DataFrame(
                    df_unique_sub.reset_index(drop=True).loc[:(max_seq-1), :].apply(lambda s:"{}: {:,d}".format(s["value"], s["COUNT"]), axis=1)
                ).T
                
            return pd.concat(unique_values_top50_)
            
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 


    def get_stats_numerical_column(self, df_in, quantile_points=[s/10 for s in range(0, 11, 1)], na_drop=True, na_fill=-999): 
        try: 
            clnms_orig = pd.Series(df_in.columns)
            cond_raw = df_in.dtypes != "object"
            cond_idx = pd.Series({i1: is_obj for i1, (clnm, is_obj)  in enumerate(cond_raw.items())})
            
            df_desc_ ={}
            for i1, clnm in clnms_orig[cond_idx].items(): 
                if na_drop: 
                    tmp_series = df_in.loc[:, clnm].dropna()
                else: 
                    tmp_series = df_in.loc[:, clnm].fillna(na_fill)
                
                tmp_dict = {"{}%".format(10*i1):qt for i1, qt in enumerate(np.quantile(tmp_series, q=quantile_points))}
                tmp_dict.update(
                    {
                        "mean": np.mean(df_in.loc[:, clnm]), 
                        "std": np.std(df_in.loc[:, clnm])
                    }
                )
                
                df_desc_[(i1, clnm)] = pd.DataFrame([tmp_dict])
            
            return pd.concat(df_desc_)
            
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 
