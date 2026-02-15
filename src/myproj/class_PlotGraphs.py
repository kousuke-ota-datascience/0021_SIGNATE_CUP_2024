import pandas as pd
import numpy as np

from multiprocessing import Pool

import matplotlib
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

matplotlib.rcParams['font.family'] = 'IPAexGothic'


class PlotGraphs_Exception(Exception): 
    def __init__(self, msg):
        self._msg = msg

    def __str__(self):
        return self._msg


class PlotGraphs(): 
    def __init__(self, 
                 logger, 
                 color_set=[
                    '#333333', '#FF0000', '#00FF00', '#0000FF', '#FFFF00',
                    '#FF00FF', '#00FFFF', '#00E7EF', '#61D600', '#DCDCDC', 
                    '#D80084', '#FFE700', '#EFEFEF'
                 ], 
                 data_label_digit_str="{:,.01f}", 
                 edgecolors=["#333333"], 
                 linestyles=["solid"], 
                 linewidth=0.75):
        self._logger=logger
        self._color_set=color_set
        
        self._data_label_digit_str=data_label_digit_str
        self._edgecolors=edgecolors
        self._linestyles=linestyles
        self._linewidth=linewidth
        
        pass
    
    
    def get_empty_dict_for_plot(self, plot_type="bar"): 
        try: 
            if plot_type=="bar": 
                ret_dict={
                    0: {
                        "title": "graph title", 
                        "data": pd.DataFrame(index=["axis01_valu01", "axis01_valu02","axis01_valu03"], columns=["axis02_valu01", "axis02_valu02","axis02_valu03"]), 
                        "axisName_01": "name of x-axis in graph (pivot index)", 
                        "axisName_02": "name of data segment (pivot columns)",
                        "values": "name of y-axis in graph (pivot values)", 
                        "axisScale": {
                            "x": [-999, 999], 
                            "y": [-999, 999]
                        }
                    }
                }
            elif (plot_type=="scatter")|(plot_type=="line"):
                ret_dict={
                    0: {
                        "title": "graph title", 
                        "data": {
                            0:{
                                "name":"data name", 
                                "val":{
                                    "x":np.array([0, 1, 2, 3, 4, 5, 6, 7, 9, 9]), 
                                    "y":np.array([9, 8, 7, 6, 7, 4, 3, 2, 1, 0])
                                }
                            }
                        }, 
                        "axisName_01": "name of x-axis in graph", 
                        "axisName_02": "name of y-axis in graph",
                        "axisScale": {
                            "x": [-999, 999], 
                            "y": [-999, 999]
                        }
                    }
                }

            return ret_dict
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 
    
    def plotBarChart_vert_sum(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        isShowLegend=True
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                df = dict_i1['data']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                bottomData = np.array([float(0) for s in range(0, len(df), 1)])
                id_data = [colName for i1,colName in enumerate(df.index)]

                ## j1=0
                ## axis_02 = df.columns[i1]
                for j1, axis_02 in enumerate(df.columns) : 
                    data = df.loc[:, axis_02].values

                    rects = ax.bar(
                        id_data, 
                        data, 
                        bottom=bottomData, 
                        color=self._color_set[j1 % len(self._color_set)], 
                        width=0.5, 
                        edgecolor='#333333', 
                        linewidth=self._linewidth
                    )

                    bottomData+=data
                ## end ; for j1, axisVal in enumerate(valList_mainAxisVal+['99_other']) : 

                del j1, axis_02

                for j1, rect in enumerate(rects):
                    height = df.loc[df.index[j1], :].sum()
                    ax.annotate(
                        self._data_label_digit_str.format(height), ## The text of the annotation
                        xy=(rect.get_x() + rect.get_width() / 2, height), ## The point (x, y) to annotate
                        xytext=(0, 0),  ## The position (x, y) to place the text at. ## in this case, 0 points vertical offset
                        textcoords="offset points",
                        ha='center', 
                        va=(lambda x:'bottom' if x>=0 else 'top')(height)
                    )
                ## end; for j1, rect in enumerate(rects):
                del j1, rect

                if isShowLegend : 
                    ax.legend(
                        df.columns.tolist(), 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_xticks([i for i, s in enumerate(id_data)])
                ax.set_xticklabels(id_data, rotation=90)

                ax.set_ylim(dict_i1['axisScale']['y'])

                ## end ; if (len(unifiedScale.keys())<=0) : 

                ax.set_title(dict_i1['title'])

                ax.set_xlabel('{}'.format(dict_i1['axisName_01']))
                ax.set_ylabel('{}'.format(dict_i1['values']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 

    ## end ; def plotBarChart_vert_sum(    

    def plotBarChart_vert_ratio(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        enableMinusValue=False, 
        isShowLegend=True
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                df = dict_i1['data'].copy().fillna(0)
                pd.DataFrame(df.T.sum().T, columns=['Total'])
                df = pd.concat([
                    df, pd.DataFrame(df.T.sum().T, columns=['Total'])
                ], axis=1)

                for colName in df.columns[~df.columns.isin(['Total'])] : 
                    df.loc[:, colName] = df.loc[:, colName] / df.loc[:, 'Total']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                bottomData = np.array([float(0) for s in range(0, len(df), 1)])
                id_data = [colName for i1,colName in enumerate(df.index)]

                ## j1=0
                ## axis_02 = df.columns[i1]

                for j1, axis_02 in enumerate(df.columns[~df.columns.isin(['Total'])]) : 
                    data = df.loc[:, axis_02].values

                    rects = ax.bar(
                        id_data, 
                        data, 
                        bottom=bottomData, 
                        color=self._color_set[j1 % len(self._color_set)], 
                        width=0.5, 
                        edgecolor='#333333', 
                        linewidth=self._linewidth
                    )

                    bottomData+=data
                ## end ; for j1, axisVal in enumerate(valList_mainAxisVal+['99_other']) : 

                del j1, axis_02

                for j1, rect in enumerate(rects):
                    ax.annotate(
                        self._data_label_digit_str.format(df.loc[df.index[j1], 'Total']), ## The text of the annotation
                        xy=(rect.get_x() + rect.get_width() / 2, 1), ## The point (x, y) to annotate
                        xytext=(0, 0),  ## The position (x, y) to place the text at. ## in this case, 0 points vertical offset
                        textcoords="offset points",
                        ha='center', 
                        va='bottom'
                    )
                ## end; for j1, rect in enumerate(rects):
                del j1, rect

                if isShowLegend : 
                    ax.legend(
                        df.columns.tolist(), 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_xticks([i for i, s in enumerate(id_data)])
                ax.set_xticklabels(id_data, rotation=90)

                if enableMinusValue : 
                    ax.set_ylim([-1.2, 1.2])
                    ax.set_yticks([-1.0, -0.5, 0.0, 0.5, 1.0])
                    ax.set_yticklabels(['-100%', '-50%', '0%', '50%', '100%'])
                else :
                    ax.set_ylim([0, 1.2])
                    ax.set_yticks([0.0, 0.5, 1.0])
                    ax.set_yticklabels(['0%', '50%', '100%'])

                ax.set_title(dict_i1['title'])

                ax.set_xlabel('{}'.format(dict_i1['axisName_01']))
                ax.set_ylabel('{}'.format(dict_i1['values']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise
    ## end ; def plotBarChart_vert_ratio(


    ## --------------------------------------------------------------------
    
    def plotBarChart_vert_side_by_side(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        isShowLegend=True
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                df = dict_i1['data']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                bottomData = np.array([float(0) for s in range(0, len(df), 1)])
                id_data = [colName for i1,colName in enumerate(df.index)]

                num_of_ctgry = len(df.columns)
                bar_width=1/(num_of_ctgry+1) ## +1 は見やすさのため
                ## j1=0
                ## axis_02 = df.columns[i1]
                for j1, axis_02 in enumerate(df.columns) : 
                    data = df.loc[:, axis_02].values

                    rects = ax.bar(
                        [i-(bar_width*(num_of_ctgry-1)/2)+j1*bar_width for i, s in enumerate(id_data)], 
                        data, 
                        color=self._color_set[j1 % len(self._color_set)], 
                        width=bar_width, 
                        edgecolor=self._edgecolors[j1 % len(self._edgecolors)], 
                        linewidth=self._linewidth, 
                        linestyle=self._linestyles[j1 % len(self._linestyles)]
                    )

                ## end ; for j1, axisVal in enumerate(valList_mainAxisVal+['99_other']) : 
                del j1, axis_02

                for j1, rect in enumerate(rects):
                    mnth=[s3 for s3 in df.index][j1]
                    val_j1=df.loc[mnth, :]
                    for j2, val_j2 in enumerate(val_j1.items()): 
                        height = val_j2[1]
                        ax.annotate(
                            self._data_label_digit_str.format(height), ## The text of the annotation
                            ## xy=(rect.get_x()+(j2-1-(num_of_ctgry/2))*bar_width, height), ## The point (x, y) to annotate ## なぜ j2-1 でうまくいくかは不明、これでうまくいった
                            xy=(rect.get_x() + (j2 + 1.5 - num_of_ctgry)*rect.get_width(), height), 
                            xytext=(0, 0),  ## The position (x, y) to place the text at. ## in this case, 0 points vertical offset
                            textcoords="offset points",
                            ha='center', 
                            va=(lambda x:'bottom' if x>=0 else 'top')(height)
                        )
                    ## end ; for j2, val_j2 in enumerate(val_j1.items()): 
                    del j2, val_j2
                    del mnth, val_j1
                ## end ; for j1, rect in enumerate(rects):
                del j1, rect

                if isShowLegend : 
                    ax.legend(
                        df.columns.tolist(), 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_xticks([i for i, s in enumerate(id_data)])
                ax.set_xticklabels(id_data, rotation=90)

                ax.set_ylim(dict_i1['axisScale']['y'])

                ## end ; if (len(unifiedScale.keys())<=0) : 

                ax.set_title(dict_i1['title'])

                ax.set_xlabel('{}'.format(dict_i1['axisName_01']))
                ax.set_ylabel('{}'.format(dict_i1['values']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 

    ## end ; def plotBarChart_vert_side_by_side(    

    
    ## --------------------------------------------------------------------
    
    def plotBarChart_holiz_sum(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        isShowLegend=True
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'values', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                df = dict_i1['data']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                leftData = np.array([float(0) for s in range(0, len(df), 1)])
                id_data = [colName for i1,colName in enumerate(df.index)]

                ## j1=0
                ## axis_02 = df.columns[i1]
                for j1, axis_02 in enumerate(df.columns) : 
                    data = df.loc[:, axis_02].values

                    rects = ax.barh(
                        id_data, 
                        data, 
                        left=leftData, 
                        color=self._color_set[j1 % len(self._color_set)], 
                        height=0.5, 
                        edgecolor='#333333', 
                        linewidth=self._linewidth
                    )

                    leftData+=data
                ## end ; for j1, axisVal in enumerate(valList_mainAxisVal+['99_other']) : 

                del j1, axis_02

                for j1, rect in enumerate(rects):
                    width = df.loc[df.index[j1], :].sum()
                    ax.annotate(
                        self._data_label_digit_str.format(width), ## The text of the annotation
                        xy=(width, rect.get_y()+rect.get_height()/2 ), ## The point (x, y) to annotate
                        xytext=(0, 0),  ## The position (x, y) to place the text at. ## in this case, 0 points vertical offset
                        textcoords="offset points",
                        ha=(lambda x:'left' if x>=0 else 'right')(width), 
                        va='center'
                    )
                ## end; for j1, rect in enumerate(rects):
                del j1, rect

                if isShowLegend : 
                    ax.legend(
                        df.columns.tolist(), 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_yticks([i for i, s in enumerate(id_data)])
                ax.set_yticklabels(id_data)

                ax.set_xlim(dict_i1['axisScale']['x'])

                ax.set_title(dict_i1['title'])

                ax.set_ylabel('{}'.format(dict_i1['axisName_01']))
                ax.set_xlabel('{}'.format(dict_i1['values']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 
    ## end ; def plotBarChart_holiz_sum(


    def plotScatterChart(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        isShowLegend=True
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                ## df = dict_i1['data']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                ## j1=0
                ## v = dict_i1['data'][j1]
                for j1, v in dict_i1['data'].items() : 
                    rects = ax.scatter(
                        v["val"]["x"], 
                        v["val"]["y"], 
                        color=self._color_set[j1 % len(self._color_set)], 
                        s=10
                    )
                ## end ; for j1, v in dict_i1['data'].items() : 
                del j1, v

                if isShowLegend : 
                    ax.legend(
                        [vv['name'] for kk,vv in dict_i1['data'].items()], 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_xlim(dict_i1['axisScale']['x'])
                ax.set_ylim(dict_i1['axisScale']['y'])

                ax.set_title(dict_i1['title'])

                ax.set_xlabel('{}'.format(dict_i1['axisName_01']))
                ax.set_ylabel('{}'.format(dict_i1['axisName_02']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 
    ## end ; def plotScatterChart(





    def plotLineChart(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        isShowLegend=True, 
        linestyle_set=["solid"] ## ["solid", "dotted", "dashed"]
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                df = dict_i1['data']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                ## j1=0
                ## v = dict_i1['data'][j1]
                for j1, v in dict_i1['data'].items() : 
                    rects = ax.plot(
                        v['val']['x'], 
                        v['val']['y'], 
                        color=self._color_set[j1 % len(self._color_set)], 
                        linestyle=linestyle_set[j1 % len(linestyle_set)]
                    )
                ## end ; for j1, v in dict_i1['data'].items() : 
                del j1, v

                if isShowLegend : 
                    ax.legend(
                        [vv['name'] for kk,vv in dict_i1['data'].items()], 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_xlim(dict_i1['axisScale']['x'])
                ax.set_ylim(dict_i1['axisScale']['y'])

                ax.set_title(dict_i1['title'])

                ax.set_xlabel('{}'.format(dict_i1['axisName_01']))
                ax.set_ylabel('{}'.format(dict_i1['axisName_02']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 

    ## end ; def plotLineChart(


    def plotLineChart_with_assist_line(
        self, 
        dict_data:'dictionary', 
        wholeFigSize_width=12, 
        wholeFigSize_height=8, 
        subplotNumber_width=1, 
        subplotNumber_height=1, 
        subplots_adjust={'bottom':0.3, 'top':0.85, 'left':0.1, 'right':0.85, 'wspace':0.5, 'hspace':0.5}, 
        dirPath_outPng='', 
        fileName_outPng='', 
        titleStr_suptitle='', 
        isShowLegend=True, 
        color_set_assist=["#EA0000"], 
        linestyle_set=["solid"],  ## ["solid", "dotted", "dashed"]
        linestyle_set_assist=["dotted"]
    ) : 
        try: 
            isValid = True
            for i1, dict_i1 in dict_data.items() : 
                isValid = isValid & (list(dict_i1.keys()) == ['title', 'data', 'axisName_01', 'axisName_02', 'axisScale'])
            ## end ; for i1, dict_i1 in dict_data.items() : 

            if not isValid : 
                error_message = "key of dict_data must be ['title', 'data', 'axisName_01', 'axisName_02', 'axisScale']"
                raise PlotGraphs_Exception(error_message)
            ## end ; if not isValid : 

            plt.rcParams["font.size"] = 12
            fig = plt.figure(figsize=(wholeFigSize_width, wholeFigSize_height))  # 全体枠の大きさ (w, h) inch

            ## i1 = 0
            ## dict_i1 = dict_data[i1]
            for i1, dict_i1 in dict_data.items() : 

                df = dict_i1['data']

                subplotPosition = i1+1

                ax = fig.add_subplot(subplotNumber_height, subplotNumber_width, subplotPosition) # サブプロットの位置 (vertical, horizontal, number)
                fig.subplots_adjust(
                    bottom=subplots_adjust['bottom'], 
                    top=subplots_adjust['top'], 
                    left=subplots_adjust['left'], 
                    right=subplots_adjust['right'], 
                    wspace=subplots_adjust['wspace'], 
                    hspace=subplots_adjust['hspace']
                )

                ## j1=0
                ## v = dict_i1['data'][j1]
                for j1, v in dict_i1['data'].items() : 
                    rects = ax.plot(
                        v['val']['x'], 
                        v['val']['y'], 
                        color=self._color_set[j1 % len(self._color_set)], 
                        linestyle=linestyle_set[j1 % len(linestyle_set)]
                    )
                ## end ; for j1, v in dict_i1['data'].items() : 
                del j1, v

                for j1, v in dict_i1['assist_data'].items() : 
                    rects = ax.plot(
                        v['val']['x'], 
                        v['val']['y'], 
                        color=color_set_assist[j1 % len(color_set_assist)], 
                        linestyle=linestyle_set_assist[j1 % len(linestyle_set_assist)]
                    )
                ## end ; for j1, v in dict_i1['data'].items() : 
                del j1, v

                if isShowLegend : 
                    ax.legend(
                        ## [vv['name'] for kk,vv in dict_i1['data'].items()]+[vv['name'] for kk,vv in dict_i1['assist_data'].items()], 
                        [vv['name'] for kk,vv in dict_i1['data'].items()], 
                        bbox_to_anchor=(1, 1), 
                        loc='upper left', 
                        borderaxespad=0
                    )

                ax.set_xlim(dict_i1['axisScale']['x'])
                ax.set_ylim(dict_i1['axisScale']['y'])

                ax.set_title(dict_i1['title'])

                ax.set_xlabel('{}'.format(dict_i1['axisName_01']))
                ax.set_ylabel('{}'.format(dict_i1['axisName_02']))

                ax.grid(which='major', alpha=0.5, linestyle='-')

            ## end ; for i1, dict_i1 in dict_data.items() : 

            plt.suptitle(titleStr_suptitle)

            if ((dirPath_outPng!='')&(fileName_outPng!='')) : 
                plt.savefig(dirPath_outPng+'/'+fileName_outPng, bbox_inches="tight") 
            else : 
                plt.show()
            ## end ; if ((dirPath_outPng!='')&(fileName_outPng!='')) : 

            plt.close()

            return 0
        except Exception as e: 
            self._logger.error(e, exc_info=True)
            raise 

    ## end ; def plotLineChart_with_assist_line(    