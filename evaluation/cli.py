"""Command-line interface for RAG evaluation harness."""

import argparse
import sys

from evaluation.harness import run_evaluation
from evaluation.report import generate_markdown_report, save_report


def create_parser() -> argparse.ArgumentParser:
    """Create argument parser for CLI."""
    parser = argparse.ArgumentParser(
        description="RAG Evaluation Harness - Measure retrieval precision and recommendation quality",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  uv run python -m evaluation.cli                    # Run all test cases
  uv run python -m evaluation.cli --test-ids 1 2 3  # Run specific tests
  uv run python -m evaluation.cli --skip-llm        # Retrieval only (faster)
  uv run python -m evaluation.cli --verbose         # Show progress
        """,
    )

    parser.add_argument(
        "--test-ids",
        type=int,
        nargs="+",
        help="Run specific test case IDs (default: all)",
    )

    parser.add_argument(
        "--skip-llm",
        action="store_true",
        help="Skip recommendation evaluation (retrieval only, faster)",
    )

    parser.add_argument(
        "--reranker",
        type=str,
        choices=["MiniLM", "TinyBERT", "BGE"],
        default="BGE",
        help="Reranker model to use (default: BGE)",
    )

    parser.add_argument(
        "--top-k",
        type=int,
        default=3,
        help="Number of chunks for precision@k evaluation (default: 3)",
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Output report path (default: auto-generated in reports/)",
    )

    parser.add_argument(
        "--output-dir",
        type=str,
        default="reports",
        help="Output directory for reports (default: reports/)",
    )

    parser.add_argument(
        "--verbose",
        "-v",
        action="store_true",
        help="Print detailed progress",
    )

    parser.add_argument(
        "--quiet",
        "-q",
        action="store_true",
        help="Suppress all output except errors",
    )

    parser.add_argument(
        "--no-report",
        action="store_true",
        help="Skip report generation (just print summary)",
    )

    return parser


def main(args: list[str] | None = None) -> int:
    """
    CLI entry point.

    Args:
        args: Command-line arguments (defaults to sys.argv[1:])

    Returns:
        Exit code (0 for success)
    """
    parser = create_parser()
    parsed = parser.parse_args(args)

    # Handle verbose/quiet conflict
    verbose = parsed.verbose and not parsed.quiet

    if not parsed.quiet:
        print("RAG Evaluation Harness")
        print("=" * 50)
        print()

    # Run evaluation
    try:
        report = run_evaluation(
            test_case_ids=parsed.test_ids,
            top_k_eval=parsed.top_k,
            reranker_model=parsed.reranker,
            skip_recommendation=parsed.skip_llm,
            verbose=verbose,
        )
    except Exception as e:
        print(f"Error running evaluation: {e}", file=sys.stderr)
        return 1

    # Generate and save report
    if not parsed.no_report:
        try:
            markdown = generate_markdown_report(report)

            if parsed.output:
                # Use specified output path
                output_path = parsed.output
                with open(output_path, "w") as f:
                    f.write(markdown)
            else:
                # Auto-generate in output directory
                output_path = save_report(markdown, output_dir=parsed.output_dir)

            if not parsed.quiet:
                print()
                print(f"Report saved to: {output_path}")

        except Exception as e:
            print(f"Error generating report: {e}", file=sys.stderr)
            return 1

    # Print summary if not quiet
    if not parsed.quiet:
        print()
        print("Summary")
        print("-" * 30)
        print(f"Test Cases: {report.total_test_cases}")
        print(f"Passed: {report.passed_count} (precision@3 >= {report.precision_threshold})")
        print(f"Failed: {report.failed_count}")
        if report.error_count > 0:
            print(f"Errors: {report.error_count}")
        print(f"Avg Precision@3: {report.avg_precision_at_3:.2%}")
        print(f"Avg Recall@3: {report.avg_recall_at_3:.2%}")
        if not parsed.skip_llm:
            print(f"Avg Keyword Match: {report.avg_keyword_match_rate:.2%}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
