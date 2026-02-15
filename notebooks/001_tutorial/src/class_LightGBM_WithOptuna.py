import sys
import os

import time
import datetime
from dateutil.relativedelta import relativedelta

import pickle
import yaml
import glob

import numpy as np
import pandas as pd
import re

import sklearn
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
from sklearn.metrics import mean_squared_error
from sklearn.metrics import mean_absolute_percentage_error
from sklearn.ensemble import RandomForestRegressor

import optuna

import lightgbm

## -----------------------------------------------------------------------------------------------------
path_sys_base="/usr/local/workdir"
## path_sys_base="/home/jovyan/work"
path_common_lib="{}/common/lib".format(path_sys_base)
sys.path.append(path_common_lib)

## -----------------------------------------------------------------------------------------------------
class LightGBM_WithOptuna_Exception(Exception): 
    def __init__(self, msg):
        self._msg = msg

    def __str__(self):
        return self._msg


class LightGBM_WithOptuna(): 
    def __init__(self, predict_type, algorithm_parameters, optuna_parameters, logger):
        try: 
            if ((predict_type=="regression")|(predict_type=="classification")): 
                self._predict_type=predict_type
            else: 
                raise LightGBM_WithOptuna_Exception("predict_type must be 'regression' or 'classification'.")
            
            self._algorithm_parameters=algorithm_parameters
            self._optuna_parameters=optuna_parameters
            self._logger=logger
            
            pass
        except Exception as e: 
            err_msg=""
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise


    def get_clf(self):
        try: 
            if self._predict_type=="regression": 
                clf = lightgbm.LGBMRegressor(verbose=-1)
            elif self._predict_type=="classification": 
                clf = lightgbm.LGBMClassifier(verbose=-1)
            
            return clf
        except Exception as e: 
            err_msg=""
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise


    def get_param_distributions(self):
        try: 
            param_distributions = {
                'n_estimators': optuna.distributions.IntLogUniformDistribution( ## 整数かつLog領域で、一定ステップで探索
                    self._algorithm_parameters["n_estimators"]["low"], 
                    self._algorithm_parameters["n_estimators"]["high"], 
                    self._algorithm_parameters["n_estimators"]["step"]
                ), 
                "max_depth": optuna.distributions.IntLogUniformDistribution( ## 整数かつLog領域で、一定ステップで探索
                    self._algorithm_parameters["max_depth"]["low"], 
                    self._algorithm_parameters["max_depth"]["high"], 
                    self._algorithm_parameters["max_depth"]["step"]
                ),
                "reg_alpha": optuna.distributions.LogUniformDistribution( ## Log領域で、探索
                    self._algorithm_parameters["reg_alpha"]["low"], 
                    self._algorithm_parameters["reg_alpha"]["high"], 
                    #self._algorithm_parameters["reg_alpha"]["step"]
                ), 
                "reg_lambda": optuna.distributions.LogUniformDistribution( ## Log領域で、一探索
                    self._algorithm_parameters["reg_lambda"]["low"], 
                    self._algorithm_parameters["reg_lambda"]["high"], 
                    #self._algorithm_parameters["reg_lambda"]["step"]
                ),
                "num_leaves": optuna.distributions.IntUniformDistribution( ## 整数かつ線形領域で、一定ステップで探索
                    self._algorithm_parameters["num_leaves"]["low"], 
                    self._algorithm_parameters["num_leaves"]["high"], 
                    self._algorithm_parameters["num_leaves"]["step"]
                ), 
                "colsample_bytree": optuna.distributions.UniformDistribution( ## 線形領域で、探索
                    self._algorithm_parameters["colsample_bytree"]["low"], 
                    self._algorithm_parameters["colsample_bytree"]["high"], 
                    #self._algorithm_parameters[colsample_bytree"]["step"]
                ),
                 "subsample": optuna.distributions.UniformDistribution( ## 線形領域で、探索
                    self._algorithm_parameters["subsample"]["low"], 
                    self._algorithm_parameters["subsample"]["high"], 
                    #self._algorithm_parameters["subsample"]["step"]
                ),
                "subsample_freq": optuna.distributions.IntUniformDistribution( ## 整数かつ線形領域で、一定ステップで探索
                    self._algorithm_parameters["subsample_freq"]["low"], 
                    self._algorithm_parameters["subsample_freq"]["high"], 
                    self._algorithm_parameters["subsample_freq"]["step"]
                ), 
                "min_child_samples": optuna.distributions.IntUniformDistribution( ## 整数かつ線形領域で、一定ステップで探索
                    self._algorithm_parameters["min_child_samples"]["low"], 
                    self._algorithm_parameters["min_child_samples"]["high"], 
                    self._algorithm_parameters["min_child_samples"]["step"]
                ),
            }
            
            return param_distributions
        except Exception as e: 
            err_msg=""
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise


    def get_OptunaSearchCV_object(self, clf, param_distributions): 
        try: 

            optuna_search = optuna.integration.OptunaSearchCV(
                clf, 
                param_distributions=param_distributions, 
                n_jobs=self._optuna_parameters["n_jobs"],
                n_trials=self._optuna_parameters["n_trials"],
                cv=self._optuna_parameters["cv"],
                random_state=self._optuna_parameters["random_state"],
                verbose=self._optuna_parameters["verbose"]
            )

            return optuna_search
        except Exception as e: 
            err_msg=""
            self._logger.error(err_msg)
            self._logger.error(e, exc_info=True)
            raise
            
    # Shoji added
    