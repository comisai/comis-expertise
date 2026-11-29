"""Tests for the home-energy skill's command. Figures are checked against
the published source named beside each test. Network reads are replaced by
fakes; the store and the command run for real in a temporary state
directory, and the incentive logic also runs on a small neutral fixture."""

import contextlib
import importlib.machinery
import importlib.util
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "skills" / "home-energy" / "scripts" / "energy"
DATA = ROOT / "skills" / "home-energy" / "references" / "data"


def load():
    sys.dont_write_bytecode = True
    loader = importlib.machinery.SourceFileLoader("energy_cli", str(SCRIPT))
    spec = importlib.util.spec_from_loader("energy_cli", loader)
    module = importlib.util.module_from_spec(spec)
    loader.exec_module(module)
    return module


# Three of HEAT's published natural gas examples (codeforboston/home-energy-analysis-tool, MIT,
# python/tests/test_rules_engine/cases/examples): bills, the station's daily mean temperatures
# in tenths of a degree F from the first bill's start, and the expected outputs from summary.json.
HEAT_CASES = {
    "example-1": {
        "inputs": {"efficiency": 0.9, "setpoint": 68, "setback": 58, "setback_hours": 7, "design": 9},
        "expected": {"balance_point": 60, "ua": 1591.0, "spread": 0.0233, "average_load": 88981.0, "max_load": 97070.0, "indoor": 65.1},
        "first_day": "2018-07-11",
        "bills": (
            "2021-06-11,2021-07-12,18,;2021-05-12,2021-06-10,42,;2021-04-10,2021-05-11,147,;2021-03-10,2021-"
            "04-09,227,;2021-02-09,2021-03-09,369,;2021-01-10,2021-02-08,380,;2020-12-11,2021-01-"
            "09,336,;2020-11-08,2020-12-10,238,;2020-10-07,2020-11-07,144,;2020-09-09,2020-10-06,39,;2020-08-"
            "11,2020-09-08,13,;2020-07-11,2020-08-10,17,;2020-06-09,2020-07-10,29,;2020-05-12,2020-06-"
            "08,58,;2020-04-09,2020-05-11,183,;2020-03-12,2020-04-08,189,;2020-02-11,2020-03-11,269,;2020-01-"
            "11,2020-02-10,321,;2019-12-12,2020-01-10,312,;2019-11-08,2019-12-11,323,;2019-10-10,2019-11-"
            "07,110,;2019-09-12,2019-10-09,38,;2019-08-13,2019-09-11,12,;2019-07-12,2019-08-12,14,;2019-06-"
            "11,2019-07-11,13,;2019-05-10,2019-06-10,48,;2019-04-10,2019-05-09,122,;2019-03-12,2019-04-"
            "09,230,;2019-02-12,2019-03-11,360,;2019-01-10,2019-02-11,453,;2018-12-08,2019-01-09,349,;2018-"
            "11-07,2018-12-07,282,;2018-10-10,2018-11-06,139,;2018-09-09,2018-10-09,23,;2018-08-09,2018-09-"
            "08,12,;2018-07-11,2018-08-08,13,"
        ),
        "temps": (
            "687 645 668 673 700 692 700 689 644 656 648 693 700 700 700 700 693 700 695 669 684 687 700 700 "
            "700 687 694 700 700 700 689 694 700 699 700 700 700 693 699 692 685 668 684 671 638 662 647 695 "
            "696 700 700 678 643 662 700 700 697 700 687 652 597 634 684 691 678 662 662 657 696 695 647 636 "
            "656 671 553 545 599 700 655 591 598 575 598 613 610 660 577 573 657 588 672 700 664 585 485 471 "
            "543 528 484 423 472 571 438 383 458 458 409 383 487 498 510 425 452 590 655 578 450 477 544 572 "
            "470 442 459 395 395 486 349 297 389 429 393 398 387 362 190 243 373 446 452 439 404 419 364 379 "
            "466 512 364 299 349 346 238 270 279 278 318 273 367 489 438 396 303 298 373 584 489 355 349 324 "
            "304 338 476 469 303 358 487 322 390 411 407 365 262 367 403 340 252 216 222 254 242 302 260 323 "
            "289 283 61 162 328 539 356 287 365 306 304 290 104 153 234 347 447 485 373 392 423 297 293 319 "
            "273 388 336 439 388 308 304 245 236 379 391 326 423 360 269 208 229 280 333 353 349 228 212 202 "
            "238 296 349 422 384 344 433 549 468 366 340 344 383 422 420 400 451 425 371 363 413 501 557 555 "
            "400 390 496 454 399 499 521 453 406 418 445 480 634 611 600 514 512 489 679 672 628 545 524 575 "
            "542 497 499 487 517 487 516 483 530 550 519 537 585 601 529 572 629 474 485 457 528 583 568 614 "
            "621 693 641 606 605 642 612 659 666 571 526 582 651 637 624 631 604 682 696 668 649 637 646 694 "
            "641 558 638 664 691 687 685 689 688 679 653 657 674 671 691 681 683 700 684 674 688 683 691 691 "
            "700 694 662 663 676 690 700 700 699 689 672 700 694 692 700 700 700 679 680 675 677 685 688 700 "
            "700 700 695 666 685 699 670 683 697 700 692 677 652 670 700 691 671 677 700 700 700 689 684 697 "
            "695 632 625 621 617 672 694 659 656 624 657 666 687 643 628 635 645 622 653 699 621 555 594 672 "
            "629 582 570 523 567 624 647 694 686 608 605 596 635 658 579 642 667 537 552 462 545 691 603 582 "
            "564 555 554 549 579 514 512 561 529 465 484 550 540 587 520 542 533 512 533 551 605 676 566 404 "
            "403 417 498 437 466 347 303 369 470 383 253 283 384 331 342 393 439 413 398 476 377 426 447 461 "
            "453 441 371 326 293 372 323 311 350 327 287 270 505 573 325 268 319 570 454 329 324 330 202 239 "
            "268 344 430 372 320 344 442 398 361 386 405 388 412 455 449 372 316 348 360 269 422 610 614 403 "
            "392 423 384 228 213 337 231 164 223 302 359 436 459 422 398 361 287 338 377 383 361 383 385 387 "
            "399 308 300 446 420 416 390 281 211 365 357 354 408 297 255 354 390 448 489 463 445 346 293 279 "
            "423 560 497 442 388 377 405 562 587 507 410 500 466 424 328 394 434 428 550 460 323 341 425 415 "
            "439 527 440 440 417 382 389 437 450 440 480 512 533 487 464 437 447 477 590 533 466 411 430 380 "
            "482 466 423 399 450 435 494 458 420 452 480 503 595 592 635 619 523 481 534 508 420 489 512 496 "
            "497 558 630 631 581 557 528 537 566 651 595 531 565 639 677 693 699 687 628 552 578 656 667 693 "
            "692 624 612 641 665 698 698 662 605 621 604 623 665 698 695 696 694 695 698 671 684 665 678 673 "
            "675 683 686 688 676 687 681 675 697 700 700 700 700 700 687 670 640 653 687 693 700 693 694 700 "
            "698 680 700 700 700 691 700 697 679 700 700 700 699 667 670 681 695 699 700 700 697 670 669 681 "
            "676 683 632 626 656 682 670 685 698 661 628 670 680 666 605 632 663 699 684 612 636 649 666 682 "
            "700 636 565 601 677 529 585 637 615 518 470 458 507 617 606 600 656 688 694 683 664 624 559 519 "
            "515 566 556 606 560 487 648 580 515 569 563 568 613 489 458 483 566 638 631 597 603 468 521 527 "
            "482 464 343 295 405 394 383 446 603 628 557 524 511 561 660 595 468 402 416 499 423 305 336 557 "
            "515 430 491 368 405 535 483 466 397 491 581 412 422 504 415 353 310 303 312 364 398 414 497 348 "
            "324 251 272 238 188 288 327 379 320 456 568 334 309 383 342 317 424 315 411 335 355 333 357 358 "
            "315 309 314 278 309 349 355 371 456 407 402 342 328 264 348 282 246 282 288 334 300 148 145 160 "
            "312 347 335 325 323 339 288 221 229 218 246 213 252 321 324 386 272 286 296 292 241 297 387 442 "
            "423 325 400 389 402 234 376 358 285 277 272 300 462 395 520 576 395 380 232 283 397 426 365 395 "
            "447 456 496 507 591 607 534 496 478 446 573 474 340 376 450 522 510 485 546 532 589 484 464 500 "
            "518 485 388 428 516 545 581 547 398 482 597 519 501 538 566 517 561 531 618 610 506 498 573 507 "
            "496 568 546 567 553 559 583 612 605 608 620 637 609 623 664 677 608 622 674 692 554 481 500 545 "
            "608 632 658 681 663 686 695 700 700 649 608 633 646 631 671 646 618 640 693 692 693 685 636 626 "
            "654 692 700 700 700 700 700 630 585 620 653 698 699 668 680 690 673 681 "
        ),
    },
    "quateman": {
        "inputs": {"efficiency": 0.97, "setpoint": 68, "setback": None, "setback_hours": None, "design": 9.5},
        "expected": {"balance_point": 51.5, "ua": 654.0, "spread": 0.0519, "average_load": 28788.0, "max_load": 39584.0, "indoor": 68},
        "first_day": "2020-10-03",
        "bills": (
            "2020-10-03,2020-11-04,29,;2020-11-06,2020-12-03,36,;2020-12-05,2021-01-07,97,;2021-01-09,2021-"
            "02-05,105,;2021-02-07,2021-03-05,98,;2021-03-07,2021-04-06,66,;2021-04-08,2021-05-05,22,;2021-"
            "05-07,2021-06-07,19,;2021-06-09,2021-07-06,7,;2021-07-08,2021-08-04,10,;2021-08-06,2021-09-"
            "08,11,;2021-09-10,2021-10-05,8,;2021-10-07,2021-11-03,13,;2021-11-05,2021-12-06,41,no;2021-12-"
            "08,2022-01-05,86,;2022-01-07,2022-02-03,132,;2022-02-05,2022-03-07,116,;2022-03-09,2022-04-"
            "04,49,;2022-04-06,2022-05-05,39,;2022-05-07,2022-06-06,20,;2022-06-08,2022-07-05,9,;2022-07-"
            "07,2022-08-03,7,;2022-08-05,2022-09-03,8,;2022-09-05,2022-10-03,8,;2022-10-05,2022-11-03,19,"
        ),
        "temps": (
            "532 527 547 570 616 550 495 643 567 508 550 568 580 599 479 463 489 580 602 614 590 588 451 504 "
            "496 457 454 327 305 421 384 369 432 598 616 619 565 499 592 662 579 453 407 420 483 408 288 332 "
            "534 529 413 479 360 373 496 478 460 426 484 558 402 413 497 405 339 298 293 293 367 394 416 453 "
            "350 304 224 247 248 220 297 315 371 332 453 531 332 307 399 330 313 410 329 390 321 339 320 327 "
            "332 307 296 315 281 338 352 340 367 448 400 391 326 318 260 355 258 235 259 278 324 290 134 130 "
            "146 282 334 328 328 331 350 298 220 243 231 230 187 230 297 306 373 259 273 283 275 248 306 383 "
            "423 413 325 372 393 399 212 350 340 263 259 275 302 445 381 527 564 383 364 205 264 389 418 348 "
            "421 446 442 455 469 525 613 482 446 468 443 568 453 320 351 445 491 495 492 516 490 589 464 443 "
            "491 475 462 402 417 464 494 586 533 384 479 594 518 480 531 523 484 535 515 607 567 493 477 554 "
            "496 486 568 541 566 551 567 609 619 625 606 642 638 577 641 700 687 613 681 700 684 548 442 478 "
            "545 670 695 670 689 681 697 700 700 700 630 579 631 664 640 659 644 630 654 699 700 698 679 622 "
            "622 630 685 700 700 700 700 698 614 572 599 640 695 699 643 659 679 666 665 662 682 694 700 696 "
            "675 675 687 687 674 672 660 689 696 689 666 671 678 639 651 674 659 667 653 681 695 700 689 678 "
            "700 700 700 700 679 657 674 700 700 700 700 696 700 699 700 700 700 669 669 700 698 665 640 637 "
            "648 657 689 667 679 698 665 638 682 684 648 691 669 645 666 650 614 626 685 689 697 655 648 636 "
            "649 564 544 549 595 589 578 560 580 597 598 594 601 615 606 625 627 640 684 577 529 516 584 636 "
            "636 522 477 518 569 498 454 453 562 597 531 490 439 380 377 382 378 445 507 506 449 548 463 429 "
            "423 395 385 592 417 360 459 490 322 327 410 411 326 317 329 316 362 479 372 326 382 530 367 315 "
            "293 319 469 422 422 416 360 529 522 374 309 248 327 348 269 249 300 330 304 367 371 382 408 460 "
            "404 244 219 385 346 283 181 339 273 90 261 332 322 65 145 401 259 322 318 132 159 256 250 320 "
            "181 155 295 179 142 150 241 352 408 285 191 174 305 377 340 373 403 480 279 167 156 283 540 429 "
            "257 235 399 403 536 239 242 193 279 192 244 365 301 217 305 499 526 379 314 364 396 359 293 389 "
            "475 425 448 536 455 500 473 400 368 403 449 468 414 260 271 376 528 527 423 391 450 474 441 443 "
            "512 460 448 489 548 541 450 548 568 429 426 476 464 477 545 481 454 467 493 497 444 451 450 492 "
            "483 482 492 572 544 472 464 459 499 519 559 621 683 678 652 637 591 535 553 612 655 624 547 555 "
            "598 675 671 640 666 628 553 566 560 594 619 612 655 664 651 648 646 653 681 665 644 639 691 635 "
            "544 604 594 612 640 653 676 691 698 656 655 662 683 700 683 663 674 692 672 680 677 644 674 692 "
            "698 686 674 681 700 700 700 700 700 700 700 700 700 694 674 680 700 699 686 695 690 697 698 700 "
            "700 700 700 695 675 687 675 647 655 657 657 671 681 691 688 699 686 686 687 686 684 683 665 679 "
            "700 693 657 611 640 675 653 630 629 617 625 663 681 686 684 663 616 582 561 660 612 585 603 622 "
            "521 555 578 637 615 597 549 501 508 531 510 539 554 610 620 508 485 493 493 581 606 625 567 539 "
            "518 581 461 480 491 528 505 551 590 601 576 409 414 446 540 593 549 482 "
        ),
    },
    "breslow": {
        "inputs": {"efficiency": 0.85, "setpoint": 68, "setback": 62, "setback_hours": 12, "design": 8.4},
        "expected": {"balance_point": 68, "ua": 444.0, "spread": 0.0787, "average_load": 28672.0, "max_load": 27340.0, "indoor": 65},
        "first_day": "2019-03-03",
        "bills": (
            "2019-03-03,2019-03-29,120,;2019-03-31,2019-04-30,88,;2019-05-02,2019-06-03,66,;2019-06-05,2019-"
            "06-27,18,;2019-06-29,2019-07-31,14,;2019-08-02,2019-08-28,13,;2019-08-30,2019-10-01,34,;2019-10-"
            "03,2019-10-28,50,;2019-10-30,2019-11-27,118,;2019-11-29,2019-12-30,158,;2020-01-01,2020-01-"
            "29,138,;2020-01-31,2020-02-26,140,;2020-02-28,2020-03-30,127,;2020-04-01,2020-04-28,86,;2020-04-"
            "30,2020-05-27,44,;2020-05-29,2020-06-26,14,;2020-06-28,2020-07-29,11,;2020-07-31,2020-08-"
            "27,9,;2020-08-29,2020-09-28,22,;2020-09-30,2020-10-27,36,;2020-10-29,2020-11-30,106,;2020-12-"
            "02,2020-12-28,131,;2020-12-30,2021-01-28,122,;2021-01-30,2021-02-26,153,;2021-02-28,2021-03-"
            "30,141,no;2021-04-01,2021-04-29,77,;2021-05-01,2021-05-28,38,;2021-05-30,2021-06-29,23,;2021-07-"
            "01,2021-07-29,10,;2021-07-31,2021-08-31,10,;2021-09-02,2021-09-28,9,;2021-09-30,2021-10-"
            "28,26,;2021-10-30,2021-11-29,102,;2021-12-01,2021-12-27,111,;2021-12-29,2022-01-27,166,"
        ),
        "temps": (
            "342 330 210 190 184 226 297 337 412 366 328 424 541 444 345 323 327 376 415 398 387 444 416 342 "
            "346 419 489 544 539 382 387 471 431 385 473 531 423 372 395 421 457 636 586 539 489 493 471 678 "
            "674 625 548 520 552 516 471 474 475 498 467 492 468 501 538 526 542 572 592 514 562 612 461 472 "
            "435 512 558 546 595 614 694 623 595 603 638 615 651 669 542 509 584 641 613 611 609 596 674 688 "
            "663 659 648 658 688 636 553 623 661 684 680 676 685 677 667 660 665 676 664 689 676 680 700 678 "
            "673 694 692 697 698 700 695 663 672 684 692 700 700 700 692 678 700 696 690 700 700 697 673 682 "
            "674 681 696 693 700 700 700 696 671 696 695 664 678 698 700 693 676 659 676 700 695 667 682 700 "
            "700 700 693 687 698 694 640 630 607 628 683 691 668 665 639 675 672 687 642 629 643 645 631 657 "
            "699 630 574 601 680 625 605 577 540 589 644 666 700 680 617 617 612 648 662 571 642 667 527 542 "
            "461 554 687 595 544 551 546 554 565 554 522 514 553 529 473 489 560 537 596 553 553 529 505 528 "
            "542 597 671 558 407 405 429 479 433 442 319 292 385 445 331 223 268 382 295 289 378 413 386 378 "
            "448 367 386 421 450 432 412 343 294 255 311 301 306 332 280 237 216 464 534 303 246 284 510 420 "
            "293 281 299 168 209 223 318 399 376 292 318 412 412 336 346 355 357 377 433 399 341 292 343 335 "
            "240 395 596 588 340 375 398 354 182 165 291 202 157 201 273 338 399 419 398 368 326 255 312 340 "
            "351 348 364 358 331 335 263 253 405 363 386 350 236 175 333 334 329 374 262 223 341 366 442 467 "
            "441 411 322 272 250 403 540 463 417 370 365 414 578 596 484 394 487 454 410 305 387 426 418 534 "
            "441 309 327 402 397 425 529 443 425 403 382 387 429 451 449 488 512 522 473 446 425 436 468 582 "
            "517 453 393 421 373 476 460 414 391 445 433 488 456 407 444 457 477 579 585 641 607 505 472 528 "
            "500 402 469 499 483 491 561 630 615 581 581 534 539 590 653 610 530 569 646 678 687 700 692 604 "
            "535 570 654 666 699 696 624 622 646 657 685 689 636 609 616 614 626 674 699 697 699 689 688 698 "
            "674 680 670 677 684 672 683 679 681 673 688 684 679 692 700 700 700 700 699 685 670 647 653 680 "
            "698 700 697 695 700 697 683 700 700 700 687 700 693 683 700 700 700 699 674 673 683 695 700 700 "
            "700 693 679 669 667 672 681 636 632 671 679 673 687 699 651 600 657 674 662 620 646 649 700 678 "
            "622 643 665 677 683 698 643 576 611 658 525 595 643 597 510 472 468 502 607 619 612 626 686 695 "
            "681 670 614 545 507 508 544 562 605 545 472 636 569 486 538 556 566 589 467 438 477 577 624 614 "
            "592 581 435 462 489 448 436 312 267 391 375 359 437 591 612 582 533 511 571 659 570 425 376 394 "
            "471 401 281 322 536 497 393 461 347 333 427 441 437 384 464 570 389 406 484 389 331 286 276 288 "
            "337 362 377 451 332 301 213 226 230 164 246 289 359 313 423 558 320 289 372 322 296 395 296 371 "
            "301 331 317 330 340 308 292 303 254 306 335 333 359 435 393 384 320 311 252 343 254 226 256 260 "
            "315 282 125 125 131 248 319 320 307 289 317 244 206 227 195 218 188 224 296 294 357 248 253 261 "
            "273 229 280 375 424 405 316 342 373 375 208 346 331 260 250 261 294 441 392 518 557 381 358 211 "
            "270 396 407 342 392 453 464 479 493 557 613 502 450 463 446 572 450 319 371 437 508 521 493 537 "
            "532 604 487 447 509 507 465 369 419 498 533 578 526 383 481 592 518 481 534 550 506 540 517 606 "
            "584 510 491 554 502 492 565 547 554 544 558 590 628 613 601 620 641 616 635 677 677 589 619 672 "
            "681 537 463 485 537 617 642 667 686 674 691 699 700 700 646 588 630 657 626 664 640 623 642 691 "
            "698 698 679 624 621 641 684 700 700 700 700 699 612 570 614 642 693 700 652 656 683 664 666 658 "
            "683 694 700 697 679 675 684 682 665 672 661 681 690 682 666 670 674 627 642 670 647 659 660 683 "
            "696 700 692 684 700 700 700 700 671 650 665 700 700 700 700 698 700 699 697 699 700 674 663 699 "
            "691 645 630 617 632 644 681 647 669 696 652 618 674 678 645 693 668 643 670 648 600 607 688 694 "
            "694 649 638 629 639 556 543 531 581 590 572 548 584 587 603 585 584 623 608 612 626 647 682 565 "
            "517 508 580 628 624 514 459 509 546 493 446 416 551 583 521 479 415 379 369 365 369 441 499 511 "
            "441 550 460 424 427 397 394 599 423 367 459 486 324 328 416 411 332 328 331 320 354 459 382 332 "
            "374 514 365 310 297 321 447 429 439 414 367 547 522 366 309 246 330 349 277 253 306 353 322 370 "
            "375 389 418 464 414 250 226 348 341 283 183 337 274 97 253 335 318 81 147 395 267 315 324 127 "
            "150 256 248 312 185 147 "
        ),
    },
}


def rule(rid, program, items, amount, **extra):
    base = {"id": rid, "in_force_from": None, "in_force_until": None, "program": program, "items": items,
            "owner_status": ["homeowner", "renter"], "payment_methods": ["rebate"], "amount": amount,
            "text": f"Test incentive {rid}.", "source": {"cite": f"Program {program}", "url": f"https://example.com/{rid}"}}
    base.update(extra)
    return base


# A neutral state "ZZ" that exercises every eligibility rule the command applies.
FIXTURE = {
    "about": "test fixture", "checked": "2026-10-15", "covers": {"from": "2026-10-13", "until": "2026-12-31"},
    "snapshot": {"source": "https://example.com", "commit": "0" * 40, "date": "2026-10-13", "license": "Apache-2.0"},
    "authorities": {
        "zz-state": {"name": "ZZ Energy Office", "type": "state", "area": {"statewide": True}},
        "zz-utility-a": {"name": "Utility A", "type": "utility", "area": {"utilities": ["zz-utility-a"]}},
        "zz-utility-b": {"name": "Utility B", "type": "utility", "area": {"utilities": ["zz-utility-b"]}},
        "zz-county": {"name": "Example County", "type": "county", "area": {"counties": ["Example County"]}},
    },
    "programs": {
        "p-state": {"name": "State Program", "url": "https://example.com/s", "authority": "zz-state", "authority_type": "state"},
        "p-util": {"name": "Utility A Rebates", "url": "https://example.com/u", "authority": "zz-utility-a", "authority_type": "utility"},
        "p-county": {"name": "County Program", "url": "https://example.com/c", "authority": "zz-county", "authority_type": "county"},
    },
    "income_limits": {"zz-80ami": {"type": "ami-percentage", "source_url": "https://example.com", "thresholds": {"percentage": 80}}},
    "geo_groups": {},
    "counties": {"Example County": "99001", "Other County": "99003"},
    "relationships": {"exclusions": {"ZZ-5": {"ids": ["ZZ-1"]}}},
    "rules": [
        rule("ZZ-1", "p-state", ["ducted_heat_pump"], {"type": "dollar_amount", "number": 1000}),
        rule("ZZ-2", "p-util", ["heat_pump_water_heater"], {"type": "percent", "number": 0.5, "maximum": 2000},
             owner_status=["homeowner"]),
        rule("ZZ-3", "p-state", ["ducted_heat_pump"], {"type": "dollar_amount", "number": 8000}, low_income="zz-80ami"),
        rule("ZZ-4", "p-state", ["ductless_heat_pump"], {"type": "dollar_amount", "number": 500}, paused=True),
        rule("ZZ-5", "p-county", ["ducted_heat_pump"], {"type": "dollars_per_unit", "number": 500, "unit": "ton",
                                                         "maximum": 3000}),
        rule("ZZ-6", "p-state", ["ducted_heat_pump"], {"type": "dollar_amount", "number": 700},
             in_force_from="2026-12-01"),
    ],
}


class EnergyTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = tempfile.TemporaryDirectory()
        shutil.copytree(DATA, Path(cls.data.name) / "data")
        (Path(cls.data.name) / "data" / "incentives" / "ZZ.json").write_text(json.dumps(FIXTURE), encoding="utf-8")

    @classmethod
    def tearDownClass(cls):
        cls.data.cleanup()

    def setUp(self):
        self.state = tempfile.TemporaryDirectory()
        self.saved = os.environ.get("XDG_STATE_HOME")
        os.environ["XDG_STATE_HOME"] = self.state.name
        self.energy = load()
        self.energy.DATA = Path(self.data.name) / "data"
        self.requests = []
        self.answers = {}
        self.energy.get_json = self.fake_get_json

    def tearDown(self):
        if self.saved is None:
            os.environ.pop("XDG_STATE_HOME", None)
        else:
            os.environ["XDG_STATE_HOME"] = self.saved
        self.state.cleanup()

    def fake_get_json(self, url, timeout=30.0, headers=None):
        self.requests.append(url)
        for prefix, answer in self.answers.items():
            if url.startswith(prefix):
                if isinstance(answer, Exception):
                    raise answer
                return answer
        raise AssertionError(f"unexpected read of {url}")

    def run_cli(self, *argv, today="2026-10-15"):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.energy.main(["--json", "--today", today, *argv])
        return code, json.loads(out.getvalue())

    def text(self, *argv):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = self.energy.main(list(argv))
        return code, out.getvalue()

    def write(self, name, content):
        path = Path(self.state.name) / name
        path.write_text(content, encoding="utf-8")
        return str(path)

    def statuses(self, *argv):
        code, out = self.run_cli("incentives", "--state", "ZZ", *argv)
        self.assertEqual(code, 0, out)
        return {row["id"]: row for row in out["incentives"]}, out


class Incentives(EnergyTest):
    def test_missing_facts_make_check_and_the_paused_and_upcoming_stay_apart(self):
        rows, out = self.statuses()
        self.assertEqual(rows["ZZ-1"]["status"], "likely")
        self.assertEqual(rows["ZZ-2"]["status"], "check")
        self.assertIn("electric utility", rows["ZZ-2"]["why"])
        self.assertIn("income", rows["ZZ-3"]["why"])
        self.assertEqual(rows["ZZ-4"]["status"], "paused")
        self.assertEqual((rows["ZZ-6"]["status"], rows["ZZ-6"]["notes"]), ("upcoming", "opens 2026-12-01"))
        self.assertIn("1 opening later", out["summary"])
        rows, _ = self.statuses("--on", "2026-12-01")
        self.assertEqual(rows["ZZ-6"]["status"], "likely")
        self.assertEqual(out["credit"], self.energy.CREDIT_RA)

    def test_owner_status_and_utility_decide(self):
        rows, _ = self.statuses("--all", "--owner", "renter")
        self.assertEqual(rows["ZZ-2"]["status"], "no")
        rows, _ = self.statuses("--owner", "homeowner", "--utility", "zz-utility-b", "--all")
        self.assertEqual(rows["ZZ-2"]["status"], "no")
        rows, _ = self.statuses("--owner", "homeowner", "--utility", "zz-utility-a", "--cost", "3000")
        self.assertEqual((rows["ZZ-2"]["status"], rows["ZZ-2"]["estimate"]), ("likely", 1500))
        self.assertEqual(rows["ZZ-2"]["amount"], "50% of cost, up to $2,000")

    def test_area_median_income_adjusts_for_household_size(self):
        # Rewiring America's adjustAMI (src/lib/ami-evcredit-calculation.ts): 10% off per person
        # under four, 8% added per person over four, rounded to $50.
        adjust = self.energy.adjust_ami
        self.assertEqual([adjust(100000, n) for n in (1, 3, 4, 6)], [70000, 90000, 100000, 116000])
        rows, _ = self.statuses("--income", "72000", "--household", "3", "--ami", "100000")
        self.assertEqual(rows["ZZ-3"]["status"], "likely")  # 80% of $90,000 is $72,000
        rows, _ = self.statuses("--income", "72100", "--household", "3", "--ami", "100000", "--all")
        self.assertEqual(rows["ZZ-3"]["status"], "no")
        rows, _ = self.statuses("--ami-percent", "65")
        self.assertEqual(rows["ZZ-3"]["status"], "likely")

    def test_county_and_exclusions(self):
        rows, _ = self.statuses("--county", "example", "--size", "4", "--all")
        self.assertEqual((rows["ZZ-5"]["status"], rows["ZZ-5"]["estimate"]), ("likely", 2000))
        self.assertEqual(rows["ZZ-1"]["status"], "no")  # replaced by ZZ-5 when that applies
        self.assertIn("ZZ-5", rows["ZZ-1"]["why"])
        rows, _ = self.statuses("--county", "Other County", "--all")
        self.assertEqual(rows["ZZ-5"]["status"], "no")

    def test_refusals_outside_the_data(self):
        code, out = self.run_cli("incentives", "--state", "ZZ", today="2027-01-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("incentives", "--state", "ZZ", "--on", "2026-10-01")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))
        code, out = self.run_cli("incentives", "--state", "PR")
        self.assertEqual((code, out["code"]), (1, "not_covered"))
        code, out = self.run_cli("incentives", "--state", "ZZ", "--utility", "utility-a")
        self.assertEqual(code, 2)
        self.assertIn("zz-utility-a", out["message"])
        code, out = self.run_cli("incentives", "--state", "ZZ", "--items", "hovercraft")
        self.assertEqual((code, out["code"]), (2, "usage"))

    def test_every_state_file_is_a_dated_rule_file_with_sources(self):
        energy = self.energy
        energy.DATA = DATA
        files = sorted((DATA / "incentives").glob("[A-Z][A-Z].json"))
        self.assertEqual(len(files), 51)
        total = 0
        for path in files:
            rules = energy.Rules.load(path)  # unique ids and a cited source for every rule
            self.assertEqual((str(rules.start), str(rules.end)), ("2026-11-16", "2027-01-15"), path.name)
            self.assertTrue(all(r["source"]["url"].startswith("http") for r in rules.rules), path.name)
            for r in rules.rules:
                self.assertTrue(set(r["items"]) <= set(energy.constants()["items"]), (path.name, r["id"]))
            total += len(rules.rules)
        self.assertGreater(total, 4000)

    def test_a_state_page_newer_than_the_snapshot_wins(self):
        # Oregon's Home Energy Rebates page, read 2026-11-29: "No rebates are currently available."
        self.energy.DATA = DATA
        code, out = self.run_cli("incentives", "--state", "OR", "--items", "heat_pump_water_heater",
                                 "--owner", "homeowner", "--ami-percent", "60", today="2026-11-30")
        state = [r for r in out["incentives"] if r["program"].endswith(("(HEAR)", "(HOMES)"))]
        self.assertTrue(state)
        self.assertTrue(all(r["status"] == "paused" and "not available" in r["why"] + r["notes"] for r in state), state)

    def test_a_state_page_that_opens_only_some_items_pauses_the_rest(self):
        # Georgia's HEAR page, read 2026-11-29: reopened for single-family homes, limited to
        # electrical wiring and panel upgrades done with a Home Efficiency Rebates project.
        self.energy.DATA = DATA
        code, out = self.run_cli("incentives", "--state", "GA", "--items", "heat_pump_water_heater,electric_panel",
                                 "--owner", "homeowner", "--ami-percent", "60", "--all", today="2026-11-30")
        hear = {r["id"]: r for r in out["incentives"] if r["id"] in ("GA-23", "GA-26")}
        self.assertEqual(hear["GA-23"]["status"], "paused")
        self.assertIn("open only for", hear["GA-23"]["why"])
        self.assertNotEqual(hear["GA-26"]["status"], "paused")
        self.assertIn("open with limits", hear["GA-26"]["notes"])

    def test_the_open_items_limit_on_a_fixture(self):
        programs = {"about": "test", "checked": "2026-11-29", "covers": {"from": "2026-11-29", "until": "2027-01-15"},
                    "rules": [{"id": "ZZ-state", "state": "ZZ", "snapshot_programs": ["zz-hear"], "program": "ZZ HEAR",
                               "status": "open_with_limits", "open_items": ["electric_panel"], "detail": "panel only",
                               "in_force_from": "2026-11-29", "in_force_until": None,
                               "source": {"cite": "ZZ page", "url": "https://example.com"}}]}
        rows = [{"id": "ZZ-1", "program_id": "zz-hear", "status": "likely", "why": "", "notes": "", "estimate": 10},
                {"id": "ZZ-2", "program_id": "zz-hear", "status": "check", "why": "", "notes": "", "estimate": 10},
                {"id": "ZZ-3", "program_id": "zz-other", "status": "likely", "why": "", "notes": "", "estimate": 10}]
        items = {"ZZ-1": ["heat_pump_water_heater"], "ZZ-2": ["electric_panel", "electric_wiring"], "ZZ-3": ["electric_stove"]}
        original = self.energy.load_json
        self.energy.load_json = lambda name: programs if name == "state-programs.json" else original(name)
        self.addCleanup(setattr, self.energy, "load_json", original)
        self.energy.apply_state_status(rows, "ZZ", self.energy.date(2026, 12, 1), items)
        self.assertEqual([r["status"] for r in rows], ["paused", "check", "likely"])
        self.assertIn("open only for", rows[0]["why"])
        self.assertIsNone(rows[0]["estimate"])
        self.assertIn("open with limits", rows[1]["notes"])
        self.assertEqual(rows[2]["notes"], "")


class Federal(EnergyTest):
    def test_energy_credits_ended_on_the_dates_in_the_law(self):
        # 26 U.S.C. 25C(i) and 25D(h) as amended by Pub. L. 119-21; IRS FS-2025-05, question 1.
        code, out = self.run_cli("federal", today="2026-01-01")
        status = {r["id"]: r["status"] for r in out["federal"]}
        self.assertEqual(status["fed-25c"], "ended 2025-12-31")
        self.assertEqual(status["fed-25d"], "ended 2025-12-31")
        self.assertEqual(status["fed-30d"], "ended 2025-09-30")
        self.assertEqual(status["fed-30c"], "in force")  # 30C runs to property placed in service by 2026-06-30
        code, out = self.run_cli("federal", today="2026-07-01")
        self.assertEqual({r["id"]: r["status"] for r in out["federal"]}["fed-30c"], "ended 2026-06-30")
        code, out = self.run_cli("federal", today="2025-12-31")
        self.assertEqual({r["id"]: r["status"] for r in out["federal"]}["fed-25c"], "in force")

    def test_heehr_caps_match_the_statute(self):
        # 42 U.S.C. 18795a(c)(3): $1,750 heat pump water heater, $8,000 heat pump, $840 stove or dryer,
        # $4,000 load service center, $1,600 insulation and air sealing, $2,500 wiring, $14,000 total.
        fed = self.energy.Rules(self.energy.load_json("federal.json"))
        heehr = next(r for r in fed.rules if r["id"] == "fed-heehr")
        self.assertEqual(heehr["caps"], {"heat_pump": 8000, "heat_pump_water_heater": 1750, "electric_stove": 840,
                                         "heat_pump_clothes_dryer": 840, "electric_panel": 4000,
                                         "insulation_air_sealing_ventilation": 1600, "electric_wiring": 2500,
                                         "total": 14000})
        # 18795a(c)(4): up to 100% of cost below 80% of area median income, 50% from 80% to 150%.
        self.assertEqual([t["share_of_cost"] for t in heehr["income_tiers"]], [1.0, 0.5])

    def test_state_status_and_heat_pump_lines_in_incentives(self):
        code, out = self.run_cli("federal", "--state", "OR", today="2026-11-30")
        self.assertEqual(out["state_programs"][0]["status"], "not_available")
        rows, out = self.statuses("--items", "heat_pump")
        self.assertIn("fed-25c", [r["id"] for r in out["federal"]])
        self.assertNotIn("fed-25d", [r["id"] for r in out["federal"]])


class HeatLoad(EnergyTest):
    def case_files(self, name):
        case = HEAT_CASES[name]
        bills = "start,end,usage,include\n" + "\n".join("".join(case["bills"]).split(";")) + "\n"
        first = date.fromisoformat(case["first_day"])
        temps = ["date,temp"] + [f"{first + timedelta(days=i)},{int(v) / 10}"
                                 for i, v in enumerate("".join(case["temps"]).split())]
        return self.write(f"{name}-bills.csv", bills), self.write(f"{name}-temps.csv", "\n".join(temps) + "\n")

    def test_matches_heats_published_examples(self):
        # HEAT's own tests compare to these within: balance point 0.1 F, heat loss rate 1 Btu/h-F,
        # loads 1 Btu/h and spread 0.01. example-1 keeps the 60 F start, quateman searches down to
        # 51.5 F, and breslow climbs until the thermostat setting stops it.
        for name, case in HEAT_CASES.items():
            bills, temps = self.case_files(name)
            i, want = case["inputs"], case["expected"]
            argv = ["heatload", "--bills", bills, "--temps", temps, "--fuel", "gas", "--efficiency", str(i["efficiency"]),
                    "--setpoint", str(i["setpoint"]), "--design-temp", str(i["design"])]
            if i["setback"] is not None:
                argv += ["--setback", str(i["setback"]), "--setback-hours", str(i["setback_hours"])]
            code, out = self.run_cli(*argv)
            self.assertEqual(code, 0, out)
            self.assertAlmostEqual(out["balance_point_f"], want["balance_point"], delta=0.1, msg=name)
            self.assertAlmostEqual(out["heat_loss_rate_btuh_per_f"], want["ua"], delta=1, msg=name)
            self.assertAlmostEqual(out["max_heat_load_btuh"], want["max_load"], delta=1, msg=name)
            self.assertAlmostEqual(out["average_heat_load_btuh"], want["average_load"], delta=1, msg=name)
            self.assertAlmostEqual(out["spread_of_winter_bills"], want["spread"], delta=0.01, msg=name)
            self.assertAlmostEqual(out["average_indoor_f"], want["indoor"], delta=0.1, msg=name)

    def test_design_temperature_from_the_county_table_and_save(self):
        bills, temps = self.case_files("example-1")
        code, out = self.run_cli("heatload", "--bills", bills, "--temps", temps, "--fuel", "gas", "--efficiency", "90",
                                 "--setpoint", "68", "--state", "MA", "--county", "Norfolk County", "--save")
        # ENERGY STAR County-Level Design Temperature Reference Guide: Norfolk, MA, 99% heating 9 F, the
        # same design temperature HEAT's example-1 (Norwood, in Norfolk County) uses.
        self.assertEqual(out["design_temp_f"], 9)
        self.assertEqual(out["max_heat_load_btuh"], 97070)
        code, out = self.run_cli("heatpump", "--capacity", "5:40000,17:50000,47:60000")
        self.assertEqual((out["design_temp_f"], out["load_btuh"]), (9, 97070))  # read back from the saved profile
        code, out = self.run_cli("heatpump", "--design-temp", "0", "--capacity", "5:40000,17:50000,47:60000")
        self.assertEqual(out["load_btuh"], round(70 * 97070 / 61))  # the saved heat loss rate at 0 F

    def test_missing_days_degree_days_and_too_few_bills(self):
        bills, temps = self.case_files("example-1")
        short = "\n".join(Path(temps).read_text().splitlines()[:-20]) + "\n"
        code, out = self.run_cli("heatload", "--bills", bills, "--temps", self.write("short.csv", short), "--fuel", "gas",
                                 "--efficiency", "0.9", "--setpoint", "68", "--design-temp", "9")
        self.assertEqual((code, out["code"]), (1, "missing_temps"))
        hdd = self.write("hdd.csv", "start,end,usage,hdd\n2025-12-01,2025-12-31,150,900\n2026-01-01,2026-01-31,180,1100\n"
                                    "2026-02-01,2026-02-28,140,850\n2026-07-01,2026-07-31,15,0\n")
        code, out = self.run_cli("heatload", "--bills", hdd, "--fuel", "gas", "--efficiency", "1", "--setpoint", "68",
                                 "--design-temp", "0")
        # Non-heating use 15/31 therm a day; December: (150 - 31 x 15/31) x 100,000 / 24 / 900 = 625 Btu/h-F.
        self.assertEqual(out["balance_point"], "fixed at the degree-day base (65 F), not fitted")
        self.assertAlmostEqual(out["bills"][0]["ua"], 625.0, delta=0.1)
        one = self.write("one.csv", "start,end,usage,hdd\n2026-01-01,2026-01-31,180,1100\n")
        code, out = self.run_cli("heatload", "--bills", one, "--fuel", "gas", "--efficiency", "1", "--setpoint", "68",
                                 "--design-temp", "0")
        self.assertEqual((code, out["code"]), (1, "too_few_bills"))

    def test_oil_hot_water_estimate(self):
        # HEAT's calculate_dhw_usage: people x 15.78 gal x 8.33 lb x (125 - 55) F / Btu per gallon /
        # (efficiency x (1 - 0.05)); with EIA's 138,500 Btu per gallon of heating oil.
        bills = self.write("oil.csv", "start,end,usage,hdd\n2025-11-15,2025-12-31,120,1200\n2026-01-01,2026-02-28,200,1900\n")
        code, out = self.run_cli("heatload", "--bills", bills, "--fuel", "oil", "--efficiency", "0.8", "--setpoint", "68",
                                 "--design-temp", "5", "--occupants", "3")
        expected = 3 * 15.78 * 8.33 * 70 / 138500 / (0.8 * 0.95)
        self.assertEqual(out["non_heating_use_per_day"], f"{expected:.3f} gallons")


class Sizing(EnergyTest):
    def test_capacity_interpolation_coverage_and_crossover(self):
        code, out = self.run_cli("heatpump", "--load", "40000", "--design-temp", "11",
                                 "--capacity", "5:30000,17:36000,47:42000")
        self.assertEqual(out["capacity_at_design_btuh"], 33000)  # halfway between 5 F and 17 F
        self.assertEqual(out["coverage_percent"], 82.5)
        # Load line: 40,000 / 59 Btu/h-F x (70 - T) crosses the 5-17 F capacity line at 16.9 F, so on a
        # half-degree grid the load is met down to 17 F.
        self.assertEqual(out["meets_load_down_to_f"], "17")
        code, out = self.run_cli("heatpump", "--load", "40000", "--design-temp", "-5",
                                 "--capacity", "5:30000,17:36000,47:42000")
        self.assertEqual(out["capacity_at_design_btuh"], 30000)
        self.assertIn("not extrapolated", out["capacity_note"])

    def test_cold_climate_criteria(self):
        # ENERGY STAR cold climate criteria (PNNL Building America Solution Center): COP at 5 F >= 1.75,
        # capacity at 5 F >= 70% of rated capacity at 47 F, HSPF2 >= 8.5 ductless or 8.1 ducted.
        code, out = self.run_cli("heatpump", "--load", "30000", "--design-temp", "5", "--capacity", "5:27000,47:40000",
                                 "--cop5", "1.7", "--hspf2", "8.3", "--ductless")
        checks = {c["criterion"]: c["passes"] for c in out["cold_climate_checks"]}
        self.assertFalse(checks["COP at 5 F, at maximum capacity"])
        self.assertFalse(checks["capacity at 5 F over rated capacity at 47 F"])  # 0.675
        self.assertFalse(checks["HSPF2 (ductless)"])
        code, out = self.run_cli("heatpump", "--load", "30000", "--design-temp", "5", "--capacity", "5:28000,47:40000",
                                 "--hspf2", "8.3")
        checks = {c["criterion"]: c["passes"] for c in out["cold_climate_checks"]}
        self.assertEqual(checks["HSPF2"], "ducted only")
        self.assertTrue(checks["capacity at 5 F over rated capacity at 47 F"])

    def test_energy_star_lookup_by_ahri(self):
        self.answers["https://data.energystar.gov/"] = [{
            "outdoor_unit_brand_name": "BrandA", "model_number": "OUT-24", "indoor_unit_model_number": "IN-24",
            "product_type": "HP - Mini or Multi Split", "ahri_reference_number": "12345", "cold_climate": "Yes",
            "heating_capacity_at_47_f_btu_h": "24000", "heating_capacity_at_17_f_btu_h": "21000",
            "heating_capacity_at_5_f_btu_h": "24000", "cop_at_5_f": "2.00", "hspf2_btu_wh": "10.0", "seer2_btu_wh": "20"}]
        code, out = self.run_cli("heatpump", "--ahri", "12345", "--load", "20000", "--design-temp", "5")
        self.assertEqual(out["capacity_at_design_btuh"], 24000)
        self.assertEqual(out["model"]["model_number"], "OUT-24")
        self.assertIn("ahri_reference_number=12345", self.requests[0])
        self.assertTrue(all(c["passes"] is True for c in out["cold_climate_checks"]))
        self.assertIn("mixed_ratings", out)  # 24,000 at 5 F above 21,000 at 17 F

    def test_design_temperatures_come_from_the_energy_star_guide(self):
        # The guide's own worked example: Travis County, TX, 98 F cooling and 30 F heating. Anchorage
        # Municipality is the one row whose name wraps in the PDF.
        for state, county, heating, cooling in (("TX", "Travis", 30, 98), ("MA", "Middlesex", 1, 88),
                                                ("AK", "Anchorage", -14, 72)):
            code, out = self.run_cli("design-temp", "--state", state, "--county", county)
            self.assertEqual((out["heating_99_f"], out["cooling_1_f"]), (heating, cooling))
        code, out = self.run_cli("design-temp", "--state", "TX", "--county", "Travs")
        self.assertEqual(code, 2)
        self.assertIn("Travis", out["message"])


class Money(EnergyTest):
    def test_fuel_switch_uses_eia_heat_contents(self):
        # EIA Btu factors: 100,000 Btu per therm, 3,412 per kWh. 1,000 therms at 90% AFUE is 90 MMBtu;
        # at COP 3 that is 90,000,000 / (3,412 x 3) = 8,792 kWh.
        code, out = self.run_cli("switch", "--from", "gas", "--usage", "1000", "--from-efficiency", "90",
                                 "--from-price", "1.50", "--to", "electric", "--to-efficiency", "3", "--to-price", "0.20")
        self.assertEqual(out["new"]["units"], "8,792 kWh")
        self.assertAlmostEqual(out["annual_savings"], 1500 - 90e6 / (3412 * 3) * 0.20, places=1)

    def test_state_price_default_comes_from_eia(self):
        # EIA Electric Power Monthly Table 5.6.B (released November 24, 2026): Massachusetts residential,
        # year to date through September 2026, 30.27 cents per kWh.
        code, out = self.run_cli("prices", "--state", "MA")
        self.assertEqual(out["prices"][0]["latest"], 30.27)
        code, out = self.run_cli("switch", "--from", "gas", "--usage", "500", "--from-efficiency", "0.95",
                                 "--from-price", "2", "--to", "electric", "--to-hspf2", "9", "--state", "MA")
        self.assertAlmostEqual(out["new"]["price"], 0.3027, places=6)
        self.assertAlmostEqual(out["new"]["efficiency"], 9 / 3.412, places=3)
        self.assertLess(out["annual_savings"], 0)
        self.assertTrue(out["summary"].endswith("a year more"))

    def test_payback(self):
        code, out = self.run_cli("payback", "--cost", "12000", "--incentives", "4000", "--savings", "800",
                                 "--years", "15", "--rate", "5")
        self.assertEqual((out["simple_payback_years"], out["lifetime_net"]), (10.0, 4000.0))
        self.assertAlmostEqual(out["net_present_value"], 800 * (1 - 1.05 ** -15) / 0.05 - 8000, places=1)
        code, out = self.run_cli("payback", "--cost", "5000", "--savings", "-50")
        self.assertIsNone(out["simple_payback_years"])
        self.assertTrue(out["payback"].startswith("never"))


class Network(EnergyTest):
    def test_solar_from_pvgis_and_pvwatts_without_a_key_in_the_address(self):
        self.answers["https://re.jrc.ec.europa.eu/"] = {"outputs": {"totals": {"fixed": {"E_y": 6000.0}},
                                                                    "monthly": {"fixed": [{"E_m": 500.0}] * 12}}}
        code, out = self.run_cli("solar", "--lat", "39.7", "--lon", "-105", "--kw", "5", "--price", "0.15",
                                 "--cost", "15000")
        self.assertEqual((out["annual_kwh"], out["value_per_year"]), (6000, 900.0))
        self.assertEqual(out["payback"]["simple_payback_years"], 16.7)
        self.assertIn("aspect=0", self.requests[0])
        self.assertIn("mountingplace=building", self.requests[0])
        self.answers["https://developer.nlr.gov/"] = self.energy.Failure("blocked", "403")
        code, out = self.run_cli("solar", "--lat", "39.7", "--lon", "-105", "--kw", "5", "--source", "pvwatts")
        self.assertEqual((code, out["code"]), (1, "needs_key"))
        self.assertNotIn("key", self.requests[-1].lower())

    def test_weather_from_open_meteo(self):
        start = date(2025, 11, 1)
        days = [start + timedelta(days=i) for i in range(151)]
        self.answers["https://archive-api.open-meteo.com/"] = {"daily": {
            "time": [d.isoformat() for d in days], "temperature_2m_mean": [30.0 if d.month in (12, 1, 2) else 45.0 for d in days]}}
        bills = self.write("w.csv", "start,end,usage\n2025-12-01,2025-12-31,124\n2026-01-01,2026-01-31,124\n"
                                    "2026-02-01,2026-02-28,112\n")
        code, out = self.run_cli("heatload", "--bills", bills, "--weather", "--lat", "42.3", "--lon", "-71.1",
                                 "--fuel", "gas", "--efficiency", "1", "--setpoint", "68", "--design-temp", "5")
        self.assertEqual(code, 0, out)
        self.assertIn("Open-Meteo", out["weather"])
        self.assertIn("start_date=2025-12-01", self.requests[0])
        self.assertIn("end_date=2026-02-28", self.requests[0])
        # Every winter day is 30 F and every bill burns 4 therms a day, so every bill gives the same heat
        # loss rate: 400,000 Btu / 24 h / 30 HDD at the 60 F starting balance point, 555.6 Btu/h-F, with
        # no spread for another balance point to improve on.
        self.assertAlmostEqual(out["heat_loss_rate_btuh_per_f"], 555.6, delta=0.1)

    def test_live_incentives_credit_rewiring_america_and_store_nothing(self):
        self.answers["https://api.rewiringamerica.org/"] = {
            "is_under_80_ami": False, "is_under_150_ami": True, "is_over_150_ami": False,
            "incentives": [{"program": "Example Program", "amount": {"type": "dollar_amount", "number": 750},
                            "payment_methods": ["rebate"], "items": ["heat_pump_water_heater"],
                            "program_url": "https://example.com/p"}]}
        code, out = self.run_cli("incentives", "--live", "--zip", "02139", "--owner", "homeowner", "--income", "90000",
                                 "--household", "3", "--items", "water_heater")
        self.assertEqual(out["incentives"][0]["amount"], "$750")
        self.assertEqual(out["income_tier"], "80% to 150% of area median income")
        self.assertIn("www.rewiringamerica.org", out["credit"])
        self.assertIn("zip=02139", self.requests[0])
        self.assertNotIn("key", self.requests[0].lower())
        self.assertEqual(list(Path(self.state.name).iterdir()), [])
        self.answers["https://api.rewiringamerica.org/"] = self.energy.Failure("upstream", "answered 401")
        code, out = self.run_cli("incentives", "--live", "--zip", "02139", "--owner", "homeowner", "--income", "1",
                                 "--household", "1")
        self.assertEqual(out["code"], "needs_key")


class Tracking(EnergyTest):
    def test_quotes_compare_and_list_open_questions(self):
        self.run_cli("quote", "add", "--contractor", "Contractor A", "--price", "20000", "--incentives", "5000",
                     "--capacity-design", "30000", "--ahri", "111", "--manual-j", "yes", "--permit", "yes",
                     "--warranty-parts", "10", "--warranty-labor", "2", "--backup", "existing boiler",
                     "--rebate-paperwork", "yes")
        self.run_cli("quote", "add", "--contractor", "Contractor B", "--price", "14000", "--capacity-design", "20000")
        code, out = self.run_cli("quote", "compare", "--load", "40000")
        rows = {r["contractor"]: r for r in out["quotes"]}
        self.assertEqual(rows["Contractor A"]["net_per_10k_btuh"], 5000.0)
        self.assertEqual(rows["Contractor B"]["coverage_percent"], 50.0)
        self.assertEqual(rows["Contractor A"]["open_questions"], 0)
        asks = [q["ask"] for q in out["questions"]]
        self.assertTrue(any("Manual J" in a for a in asks) and any("AHRI" in a for a in asks))

    def test_rebate_deadlines(self):
        code, out = self.run_cli("rebate", "add", "--program", "Utility A heat pump rebate", "--installed", "2026-10-01",
                                 "--within", "60")
        self.assertEqual(out["due"], "2026-11-30")
        code, out = self.run_cli("rebate", "list", today="2026-11-20")
        self.assertEqual((out["rebates"][0]["days_left"], out["rebates"][0]["flag"]), (10, "due within 14 days"))
        self.run_cli("rebate", "done", "1", "--on", "2026-11-21")
        code, out = self.run_cli("rebate", "list", today="2026-12-05")
        self.assertEqual((out["rebates"][0]["status"], out["rebates"][0]["flag"]), ("submitted", ""))
        code, out = self.run_cli("rebate", "done", "9")
        self.assertEqual((code, out["code"]), (1, "not_found"))

    def test_cooling_off_deadline_counts_saturdays_but_not_sundays_or_holidays(self):
        # 16 CFR 429.0(f): a business day is any calendar day except Sunday or a federal holiday.
        code, out = self.run_cli("cancel", "--signed", "2026-11-25", today="2026-11-25")
        self.assertEqual(out["cancel_by"], "2026-11-30")  # Thanksgiving skipped, Saturday counted
        code, out = self.run_cli("cancel", "--signed", "2026-10-09", today="2026-10-20")
        self.assertEqual(out["cancel_by"], "2026-10-14")  # Columbus Day skipped
        self.assertIsNone(out["days_left"])
        code, out = self.run_cli("cancel", "--signed", "2028-01-03")
        self.assertEqual((code, out["code"]), (1, "unsupported_date"))

    def test_lint_blocks_placeholders_and_checks_numbers(self):
        draft = self.write("d.txt", "Hello {{name}},\nCould you confirm the price of $19,500? We also saw $17,000.\n")
        quote = self.write("q.txt", "Quote total: $19,500.\n")
        code, out = self.run_cli("lint", draft, "--sources", quote)
        self.assertEqual(code, 1)
        self.assertIn("unfilled placeholders", out["errors"])
        self.assertEqual(out["unbacked_numbers"], ["$17,000"])
        clean = self.write("c.txt", "Hello,\nCould you confirm the total of $19,500.\n")
        code, out = self.run_cli("lint", clean, "--sources", quote)
        self.assertEqual((code, out["unbacked_numbers"]), (0, []))

    def test_text_output_has_a_help_footer_and_usage_errors_exit_2(self):
        code, out = self.text("utilities", "--state", "MA", "--find", "eversource")
        self.assertEqual(code, 0)
        self.assertIn("help[1]:", out)
        self.assertIn("ma-eversource", out)
        code, out = self.text("heatload", "--fuel", "gas")
        self.assertEqual(code, 2)
        self.assertIn("code: usage", out)


if __name__ == "__main__":
    unittest.main()
