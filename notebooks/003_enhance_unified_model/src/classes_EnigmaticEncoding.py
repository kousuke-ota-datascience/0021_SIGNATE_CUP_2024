import numpy as np
import pandas as pd

from sklearn.decomposition import PCA
from sklearn.manifold import TSNE
from sklearn.cluster import DBSCAN, KMeans
from sklearn.model_selection import  KFold

from scipy.stats import entropy

import time
            

class EnigmaticEncoding_Exception(Exception):
    def __init__(self, msg):
        self._msg = msg

    def __str__(self):
        return self._msg


class EnigmaticEncoding(): 
    def __init__(self, logger):
        self._logger = logger
        self._clnm_EF = "enigmatic_feature"
        self._clnm_EF_raw = "enigmatic_feature_raw"
    
    
    def set_TSNE_paramset(self, n_components_range, random_state_range, perplexity_range, n_iter_range): 
        try: 
            
            ret_list = [
                {"n_components":s, "random_state":t, "perplexity":u, "n_iter":v} \
                    for s in range(*n_components_range) \
                    for t in range(*random_state_range) \
                    for u in range(*perplexity_range) \
                    for v in range(*n_iter_range)
            ]

            self._TSNE_paramset = ret_list
    
        except Exception as e: 
            err_msg=""
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)
    
    
    def set_DBSCAN_paramset(self, eps_range, min_samples_range): 
        try: 
            eps_scale = 1/eps_range[2]
            min_samples_scale = 1/min_samples_range[2]
            
            eps_range_scaled = [int(eps_scale*s) for s in eps_range]
            min_samples_range_scaled = [int(min_samples_scale*s) for s in min_samples_range]
            
            val_list_={
                "eps": [s/eps_scale for s in range(*eps_range_scaled)], 
                "min_samples": [s/min_samples_scale for s in range(*min_samples_range_scaled)]
            }
            
            ret_list = [
                 {"eps":s, "min_samples":int(t)} for s in val_list_["eps"] for t in val_list_["min_samples"]
            ]

            self._DBSCAN_paramset = ret_list
    
        except Exception as e: 
            err_msg=""
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)
    
    
    def get_TSNE_paramset(self): 
        try: 
            return self._TSNE_paramset
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception()
    
    
    def get_DBSCAN_paramset(self): 
        try: 
            return self._DBSCAN_paramset
        except Exception as e: 
            err_msg=""
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)


    def reduction_dimension_with_tSNE(self, in_2d_array, n_components=3, random_state=0, perplexity=30, n_iter=1000): 
        try: 
            tsne = TSNE(
                n_components=n_components, 
                random_state=random_state, 
                perplexity=perplexity, 
                n_iter=n_iter
            )
            ret_2d_array = tsne.fit_transform(in_2d_array)
            
            return ret_2d_array
    
        except Exception as e: 
            err_msg = "Error! n_components:{}, random_state:{}, perplexity:{}, n_iter:{}".format(n_components, random_state, perplexity, n_iter)
            print(err_msg)
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)


    def get_DBSCAN_labels(self, in_2d_array, eps=0.1, min_samples=10): 
        try: 
            dbscan = DBSCAN(eps=eps, min_samples=min_samples)
            dbscan.fit(in_2d_array)
            return dbscan.labels_
    
        except Exception as e: 
            err_msg = "Error! eps:{}, min_samples:{}".format(eps, min_samples)
            print(err_msg)
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)


    def loop_exec_func_with_kwargs(self, in_func, args_tuple, kwargs_list): 
        try: 
            ret_dict = {}
            for kwargs in kwargs_list: 
                ret_dict[tuple([v for k, v in kwargs.items()])] = in_func(*args_tuple, **kwargs)
            
            return ret_dict
        except Exception as e: 
            print("Error! {}".format(kwargs))
            err_msg = ", ".join(["{}:{}".format(k, v) for k, v in kwargs.items()])
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)
            

    def concat_pkey_with_DBSCAN_label(self, df_pkey, dbscan_labes, labe_name=None): 
        try: 
            if labe_name is None: 
                dln = self._clnm_EF_raw
            else: 
                dln = labe_name
                
            ret_df = pd.concat(
                [
                    df_pkey.reset_index(drop=True), 
                    pd.DataFrame(dbscan_labes, columns=[dln])
                ], axis=1
            )
            return ret_df
        except Exception as e: 
            err_msg=""
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)

    
    ## loop_exec_func_with_kwargs で実行できるのでこれは使わない。
    # def get_DBSCAN_labels_with_paramset(self, in_2d_array): 
    #     try: 
    #         ret_dict = {}
    #         for dbscan_prm in self._DBSCAN_paramset: 
    #             eps = dbscan_prm["eps"]
    #             min_samples = dbscan_prm["min_samples"]
    #             ret_dict[(eps, min_samples)] = self.get_DBSCAN_labels(in_2d_array, eps, min_samples)
                
    #         return ret_dict
    
    #     except Exception as e: 
    #         self._logger.error(e, exc_info=True)
    #         raise 

    
    def convert_to_enigmatic_feture(self, df_in, clnm_encode_target, enigmatic_feature=None): 
        try: 
            if enigmatic_feature is None: 
                clnm_enigmatic_feature = self._clnm_EF_raw
            else: 
                clnm_enigmatic_feature = enigmatic_feature

            df_tmp = df_in.copy()
            df_tmp.loc[:, "COUNT"] = 1
            
            df_COUNT = pd.pivot_table(
                df_tmp, 
                index=clnm_enigmatic_feature, 
                values="COUNT", 
                aggfunc={"COUNT":len}
            )
    
            df_enigmatic_feature_tmp = pd.pivot_table(
                df_tmp, 
                index=clnm_enigmatic_feature, 
                columns=clnm_encode_target, 
                values="COUNT", 
                aggfunc={"COUNT":"sum"}
            ).fillna(0)
            
            df_enigmatic_feature_tmp.columns = ["{}_{:02d}".format(self._clnm_EF, i1) for i1, s in enumerate(df_enigmatic_feature_tmp.columns)]
    
            for clnm in df_enigmatic_feature_tmp.columns: 
                df_enigmatic_feature_tmp.loc[:, clnm]/=df_COUNT.loc[:, "COUNT"]

            df_enigmatic_feature_tmp = pd.concat([df_enigmatic_feature_tmp, df_COUNT], axis=1)
            
            return df_enigmatic_feature_tmp.reset_index()
    
        except Exception as e: 
            err_msg = ""
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception()

    
    def get_cluster_summary(self, df_in, clnm_encode_target, enigmatic_feature=None): 
        try:
            if enigmatic_feature is None: 
                clnm_enigmatic_feature = self._clnm_EF_raw
            else: 
                clnm_enigmatic_feature = enigmatic_feature

            ret_dict = {}
        
            if len(df_in) > 1: 
                for clnm in [s for s in df_in.columns if s != clnm_enigmatic_feature]: 
                    if clnm == "COUNT": 
                        control_val_list = [1 for i1 in df_in.index]
                    else: 
                        control_val_list = [(i1+1)/len(df_in) for i1 in df_in.index]

                    if entropy(control_val_list)==0: 
                        display(df_in)
                    else: 
                        ret_dict["entropy_lift:{}".format(clnm)] = entropy(df_in.loc[:, clnm])/entropy(control_val_list)
                
            else: 
                for clnm in df_in.columns: 
                    ret_dict["entropy_lift:{}".format(clnm)] = np.NaN

            ret_dict.update({"unique_value": len(df_in)})
            
            return ret_dict
            
        except Exception as e: 
            err_msg = "column: {}".format(clnm)
            print(err_msg)
            self._logger.error(e, exc_info=True)
            raise EnigmaticEncoding_Exception(err_msg)

    
    def get_KFold_splited_data(self, in_data, n_splits=7, shuffle=True, random_state=1234): 
        kf = KFold(n_splits=n_splits, shuffle=shuffle, random_state=random_state)
        
        if type(in_data) == np.ndarray: 
            df_tmp = pd.DataFrame(in_data)
        elif type(in_data) == pd.DataFrame: 
            df_tmp = in_data.reset_index(drop=True)
        else: 
            df_tmp = pd.DataFrame()
    
        assert len(df_tmp) > 0
        
        ret_dict = {}
        for i1, (idx1, idx2) in enumerate(kf.split(df_tmp)): 
            ret_dict[i1] = (idx1, idx2)
    
        return ret_dict
    
    
