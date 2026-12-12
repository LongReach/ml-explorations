from typing import Optional, List, Union, Tuple, Dict, Any, Set
from pandas import DataFrame, read_pickle, DatetimeIndex
from abc import abstractmethod

class Indicator(object):
    def __init__(
        self,
        type_name: str,
        parameters: Tuple,
        on_main_chart: bool = True,
        safety_window: int = 0,
        adjustable: bool = True,
    ):
        """
        :param type_name: indicator type, e.g. "SMA"
        :param parameters: tuple of parameters for indicator, e.g. (30,)
        :param on_main_chart: True if indicator should be displayed on main chart
        :param safety_window: See docstring for Chart class
        :param adjustable: see Chart docstring for explanation of adjustment
        """
        self._type_name: str = type_name
        self._parameters: Tuple = parameters
        self._dataframe: Optional[DataFrame] = None
        self._on_main_chart: bool = on_main_chart
        self._safety_window: int = safety_window
        self._adjustable: bool = adjustable

    @property
    def type_name(self):
        """Type of indicator, e.g. 'SMA'"""
        return self._type_name

    @property
    def parameters(self):
        """Tuple of parameters, e.g. (30, 0)"""
        return self._parameters

    @property
    def on_main_chart(self):
        """If this indicator is attached to the main chart, as with SMAs/EMAs"""
        return self._on_main_chart

    @property
    def safety_window(self):
        """Safety window"""
        return self._safety_window

    @property
    def name(self):
        """Name, e.g. 'SMA-30'"""
        out_str = self._type_name
        for p in self._parameters:
            out_str += f"-{p}"
        return out_str

    @property
    def adjustable(self):
        """If data for this indicator is adjustable"""
        return self._adjustable

    def compute(self, chart_dataframe: DataFrame):
        """Calculate indicator's values, add to chart's dataframe"""
        self._dataframe = chart_dataframe


class SMAIndicator(Indicator):

    def __init__(
        self,
        parameters: Tuple,
    ):
        super().__init__("SMA", parameters, on_main_chart=True, safety_window=parameters[0], adjustable=True)

    def compute(self, chart_dataframe: DataFrame):
        """Calculate indicator's values, add to chart's dataframe"""
        self._dataframe = chart_dataframe

        window = self.parameters[0]
        self._dataframe[self.name] = self._dataframe["Close"].rolling(window).mean()

        # Removing all the NULL values using dropna() method
        # self._data_frame.dropna(inplace=True)


class EMAIndicator(Indicator):

    def __init__(
        self,
        parameters: Tuple,
    ):
        super().__init__("EMA", parameters, on_main_chart=True, safety_window=parameters[0], adjustable=True)

    def compute(self, chart_dataframe: DataFrame):
        """Calculate indicator's values, add to chart's dataframe"""
        self._dataframe = chart_dataframe

        # self._data_frame[ema_name] = self._data_frame['Close'].rolling(window).mean()
        window = self.parameters[0]
        self._dataframe[self.name] = (
            self._dataframe["Close"].ewm(span=window, adjust=False).mean()
        )


class LongEntryIndicator(Indicator):

    def __init__(
        self,
        parameters: Tuple,
    ):
        super().__init__("LongEntry", parameters, on_main_chart=False, safety_window=0, adjustable=False)

    def compute(self, chart_dataframe: DataFrame):
        """Calculate indicator's values, add to chart's dataframe"""
        self._dataframe = chart_dataframe

        desired_gain = self.parameters[0]
        allowed_loss = self.parameters[1]
        max_days_in = self.parameters[2]

        num_entries = len(self._dataframe)
        self._dataframe[self.name] = [0] * num_entries
        self._dataframe["LongEntry"] = [0] * num_entries
        for index in range(num_entries):
            go_long = 0
            start_val = self._dataframe["Close"][index]
            lookahead = 0
            while lookahead < max_days_in and index + lookahead < num_entries:
                current_val = self._dataframe["Close"][index + lookahead]
                lookahead += 1
                if current_val / start_val >= desired_gain:
                    go_long = 1
                    break
                if current_val / start_val <= allowed_loss:
                    break
            self._dataframe[self.name][index] = go_long
            self._dataframe["LongEntry"][index] = go_long