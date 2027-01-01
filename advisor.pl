

:- consult('specification.pl').
:- use_module(library(http/json)).

% 1. Budget Classification

budget_band(Amount, low) :-
    integer(Amount),
    Amount > 0,
    Amount < 150000.

budget_band(Amount, medium) :-
    integer(Amount),
    Amount >= 150000,
    Amount < 300000.

budget_band(Amount, high) :-
    integer(Amount),
    Amount >= 300000.


% 2. Entry Level Rules (R1-R5)

recommend_class(entry_level, low, _, basic, r1).

recommend_class(entry_level, medium, no, balanced, r2).

recommend_class(entry_level, medium, yes, portable, r3).

recommend_class(entry_level, high, no, balanced, r4).

recommend_class(entry_level, high, yes, portable, r5).


% 3. Office Rules (R6-R10)

recommend_class(office, low, _, basic, r6).

recommend_class(office, medium, no, balanced, r7).

recommend_class(office, medium, yes, portable, r8).

recommend_class(office, high, no, business, r9).

recommend_class(office, high, yes, portable, r10).


% 4. Programming Rules (R11-R13)

recommend_class(programming, low, _, budget_too_low, r11).

recommend_class(programming, B, no, balanced, r12) :-
    member(B, [medium, high]).

recommend_class(programming, B, yes, portable, r13) :-
    member(B, [medium, high]).


% 5. Design Rules (R14-R15)


recommend_class(design, low, _, budget_too_low, r14).

recommend_class(design, B, _, creator, r15) :-
    member(B, [medium, high]).


% 6. Gaming Rules (R16-R17)

recommend_class(gaming, low, _, budget_too_low, r16).

recommend_class(gaming, B, _, gaming, r17) :-
    member(B, [medium, high]).


% 7. Main Advisor

% advise(Usage, Amount, Portability, Result).

advise(Usage, Amount, Portability, Result) :-

    member(Usage, [
        entry_level,
        office,
        programming,
        design,
        gaming
    ]),

    member(Portability, [yes, no]),

    budget_band(Amount, Budget),

    recommend_class(
        Usage,
        Budget,
        Portability,
        Class,
        Rule
    ),

    build_result(Class, Rule, Result).


% 8. Build the Recommendation

% Warning when the budget is too low.

build_result(
    budget_too_low,
    Rule,
    warning(budget_too_low, Rule)
).


% Retrieve hardware specifications.

build_result(
    Class,
    Rule,
    recommendation(
        Class,
        CPU,
        RAM,
        Storage,
        GPU,
        Rule
    )
) :-
    Class \= budget_too_low,

    specification(
        Class,
        CPU,
        RAM,
        Storage,
        GPU
    ).


% 9. JSON Output for Python UI

advise_json(Usage, Amount, Portability) :-

    ( advise(
        Usage,
        Amount,
        Portability,
        recommendation(
            Class,
            CPU,
            RAM,
            Storage,
            GPU,
            Rule
        )
    ) ->

        json_write_dict(current_output, _{
            status: ok,
            class: Class,
            cpu: CPU,
            ram: RAM,
            storage: Storage,
            gpu: GPU,
            rule: Rule
        })

    ; advise(
        Usage,
        Amount,
        Portability,
        warning(Reason, Rule)
    ) ->

        json_write_dict(current_output, _{
            status: warning,
            reason: Reason,
            rule: Rule
        })

    ;

        json_write_dict(current_output, _{
            status: invalid_input
        })

    ).