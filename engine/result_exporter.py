"""
백테스팅 결과를 CSV 파일로 저장하는 모듈.

사용 예시:
    exporter = ResultExporter(output_dir="results/")
    exporter.save(code="005930", result=backtest_result)
"""
import csv
from pathlib import Path
from typing import List, Dict, Any, Optional

from engine.backtester import BacktestResult


class ResultExporter:
    """백테스팅 결과 및 거래 내역을 CSV로 저장하는 클래스."""

    def __init__(self, output_dir: str = "results/"):
        """
        Args:
            output_dir: CSV 파일을 저장할 디렉토리 경로.
                        존재하지 않으면 자동 생성된다.
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def save(
        self,
        code: str,
        result: BacktestResult,
        trades: Optional[List[Dict[str, Any]]] = None,
    ) -> str:
        """
        백테스팅 결과를 CSV로 저장한다.

        Args:
            code:   종목 코드 (파일명에 사용됨)
            result: BacktestResult 인스턴스
            trades: 거래 내역 리스트 (선택, 없으면 result.trades 사용)

        Returns:
            저장된 파일의 절대 경로 문자열
        """
        filepath = self.output_dir / f"{code}_backtest.csv"
        self._write_summary(filepath, code, result)

        # 거래 내역 저장 (명시적으로 전달하거나 result.trades 사용)
        trade_list = trades or (
            [
                {"날짜": str(t.date), "구분": t.action, "가격": t.price, "수량": t.shares}
                for t in result.trades
            ]
            if result.trades
            else []
        )
        if trade_list:
            trades_filepath = self.output_dir / f"{code}_trades.csv"
            self._write_trades(trades_filepath, trade_list)

        return str(filepath.resolve())

    def _write_summary(self, filepath: Path, code: str, result: BacktestResult) -> None:
        """결과 요약을 CSV로 저장한다."""
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["항목", "값"])
            writer.writerow(["종목코드", code])
            writer.writerow(["총 수익률", f"{result.total_return:.4f}"])
            writer.writerow(["연환산 수익률", f"{result.annualized_return:.4f}"])
            writer.writerow(["최대 낙폭", f"{result.max_drawdown:.4f}"])
            writer.writerow(["Sharpe Ratio", f"{result.sharpe_ratio:.4f}"])
            writer.writerow(["Calmar Ratio", f"{result.calmar_ratio:.4f}"])
            writer.writerow(["거래 횟수", result.trade_count])
            writer.writerow(["승률", f"{result.win_rate:.4f}"])
            writer.writerow(["최종 자본", f"{result.final_capital:.0f}"])

    def _write_trades(self, filepath: Path, trades: List[Dict[str, Any]]) -> None:
        """거래 내역을 CSV로 저장한다."""
        if not trades:
            return
        fieldnames = list(trades[0].keys())
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(trades)
