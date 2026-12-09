# Overview
The directory contains a biblical programming language, changing some well-known keywords to biblical terms. For example, `let` is changed to `appoint`, and `const` is changed to `commandment`. The programming language has also built in a constant feature, allowing you to declare constant variables. Inside the directory, there are files used to test, measure, and run the code. this README contains instructions on how to use the files.


# Testing the Code
## Testing Valid Sample Code
The following code can be used to run files that are supposed to compile correctely and output a certain result.
To test valid sample code, use the command `python run_event.py [Your Sample .txt]`
This directory comes with the following test cases:<br>
`python run_event.py examples/event.txt`<br>
`python run_event.py examples/event_five.txt`<br>
`python run_event.py examples/event_const.txt`
The expected results for each file in this order are: { 15, 23, 15}

## Testing Bad Sample Code
The following code can be used to run files that are supposed to compile incorrectely and output an error message.
To test bad sample code, use the command `python run_event.py [Your Sample .txt]`
This directory comes with the following test cases:<br>
`python run_event.py examples/bad_token.txt`<br>
`python run_event.py examples/bad_name.txt`<br>
`python run_event.py examples/bad_syntax.txt`<br>
`python run_event.py examples/zero_divide.txt`<br>
`python run_event.py examples/bad_const.txt`

## Extended Test
The file `test_negative_cases` can test multiple bad code samples. To add your own samples to the test, add the
path extension inside the `for sample in []`on `line 51` of the `test_negative_cases` file. On valid runs it should return 0. On nonvalid runs it should return non-zero. The code is set to check for `'ExitCode != 0'`.

### Constant Feature
This directory contains code to scan for constants. Once a constant is declared, it can not be re-declared. An Parser Error will be thrown if a constant variable is re-assigned. 
To test the `const` extension, run the file `test_extended_parser`, to test a variety of test cases.
Also run `python validate_bnf.py usilang.bnf` and `python test_dispatcher.py`.

## Testing all PA files
To test all PA files, run the code `python [Name of Test.py]`, and remember to place the test file in the same folder of the targeted PA. Each test should return a Verified Token. The files that were modified only changed "let" to "appoint' to fit the programming lanugage test.
This directory contains the following PA test files.<br>
1 Grammar       `python validate_bnf.py usilang.bnf` // Modified<br>
2 Lexer         `python test_lexer.py` // Modified<br>
3 Parser        `python test_parser.py` // Modified<br>
4 Names         `python test_symtable.py` // Modified<br>
5 Scope         `python test_scope_resolver.py`<br>
6 Frames        `python test_frames.py`<br>
7 Parameters    `python test_parameters.py`<br>
8 Dispatch      `python test_dispatcher.py`<br>
9 Heap          `python test_gc.py`<br>
10 Channels     `python test_channels.py`

# Measuring
## Measuring Channels and Garabe Collector Instruction
To measure the separate stage timings, heap observations, and channel throughput, run the file `measure_part_d` or paste this command into your terminal: <br>
`python measure_part_d`

## Expected Results
Expected results should be around...<br>
Pipeline timings (per run): `Lexing 3.4447 ms, Parsing 9.0314 ms, Evaluation 0.9531 ms.`<br>
GC heap (GCHeap): `Peak 500 live handles; 0 live handles after releasing all 500 handles; 2 live handles during cycle test`<br>
Channel throughput: `148,451 msgs/sec (10,000 messages in 67.36 ms, live_count=0 after completion).`

## Bottleneck
Parsing takes the lead as it takes around 9.0314 ms to finish. Lexing just has to check a few tokens, but parsing must keep track of declarations, constants, enforce precedence. Prasing also must make recursive function calls, leading it furthur down the trail.

# Architecture

## Diagram
![Architecture diagram](PhotoForReadME/ArchitectualDiagram.png)

## AI Usage Note
AI assistance was used during development and debugging for reviewing code changes, structuring tests, designing measurement metrics, and assistance brainstorming architectual diagram; all code and test runs were executed and verified in the terminal. The AI used was Gemini.
