from __future__ import annotations

import re
from typing import Any


def get_topic_domain(topic: str, subtopic: str, document_text: str = "") -> str:
    combined = f"{topic} {subtopic}".lower()
    doc_lower = document_text[:8000].lower()

    if any(k in combined for k in ("exception", "error", "try", "except", "finally", "zerodivision", "valueerror")):
        return "exception"
    if any(k in combined for k in ("thread", "multithread", "concurrency", "synchroniz", "parallel", "race condition", "gil")):
        return "multithreading"
    if any(k in combined for k in ("turtle", "draw", "canvas", "pencolor", "fillcolor", "heading")):
        return "turtle"
    if any(k in combined for k in ("pillow", "pil", "image", "pixel", "grayscale", "rgb", "jpeg", "png", "crop", "sharpen")):
        return "pillow"
    if any(k in combined for k in ("csv", "dataset", "dataframe", "eda", "missing value", "tabular", "pandas", "dictreader")):
        return "csv"
    if any(k in combined for k in ("inheritance", "subclass", "derived", "hierarchy", "base class", "mro", "super()")):
        return "inheritance"
    if any(k in combined for k in ("polymorphism", "overload", "operator", "dunder", "magic method", "__add__", "complexnumber")):
        return "polymorphism"
    if any(k in combined for k in ("socket", "client", "server", "port", "ip", "tcp", "listen", "accept")):
        return "socket"
    if any(k in combined for k in ("abstract", "abc", "@abstractmethod")):
        return "abstract"
    if any(k in combined for k in ("class", "object", "attribute", "method", "encapsulat", "student", "employee", "oop")):
        return "oop"
    if any(k in combined for k in ("machine learning", "model", "train", "loss", "regression", "classif")):
        return "machine_learning"
    if any(k in combined for k in ("database", "sql", "query", "acid", "relational", "schema", "table")):
        return "database"
    if any(k in combined for k in ("tree", "stack", "queue", "linked list", "hash table")):
        return "data_structures"
    if any(k in combined for k in ("algorithm", "sort", "search", "dynamic programming", "complexity", "big-o")):
        return "algorithms"
    if any(k in combined for k in ("operating system", "os", "scheduling", "deadlock", "paging", "virtual memory")):
        return "operating_systems"
    if any(k in combined for k in ("network", "protocol", "osi", "udp", "http", "dns", "router")):
        return "networks"

    if "python" in doc_lower:
        if "turtle" in combined:
            return "turtle"
        if "thread" in combined:
            return "multithreading"
        if "image" in combined:
            return "pillow"
        if "csv" in combined:
            return "csv"
        if "exception" in combined or "error" in combined:
            return "exception"

    return "general"


# ==============================================================================
# MCQ DATA
# ==============================================================================

MCQ_REGISTRY: dict[str, list[dict[str, Any]]] = {
    "exception": [
        {
            "question": "In Python, which block in a try-except statement is guaranteed to execute unconditionally, making it essential for deterministic cleanup operations?",
            "options": ["A. finally", "B. else", "C. except", "D. catch"],
            "correct_slot": 0,
            "explanation": "The finally block always executes when exiting a try statement, regardless of whether an exception occurred, was caught, or caused an unhandled program exit. It is primarily used for releasing external resources such as open file handles or network connections. The else block only runs when no exceptions occur, and catch is not a valid Python keyword."
        },
        {
            "question": "Which built-in Python exception is raised when an operation or conversion receives an argument of appropriate type but invalid value (such as int('hello'))?",
            "options": ["A. ValueError", "B. TypeError", "C. KeyError", "D. IndexError"],
            "correct_slot": 0,
            "explanation": "ValueError is raised when an operation receives an argument with the right data type but an invalid value, such as attempting to parse non-numeric text as an integer. TypeError occurs when an argument has the wrong type entirely (e.g. adding a string to an integer)."
        },
        {
            "question": "What is the specific role of the 'else' block when placed after try and except blocks in Python?",
            "options": ["A. To execute code only when the try block completes successfully without raising any exceptions", "B. To catch any unexpected exceptions that were not matched by earlier except clauses", "C. To execute code only after an exception has been caught and handled", "D. To automatically retry the failed operations in the try block"],
            "correct_slot": 0,
            "explanation": "In Python, the else block executes only if the try clause does not raise any exception. Placing statements in the else block prevents accidentally catching unintended exceptions raised outside the guarded try code."
        },
        {
            "question": "Which mechanism is used to define a custom user-defined exception class in Python?",
            "options": ["A. Define a new class that inherits from Python's built-in Exception class", "B. Define a standalone function decorated with @custom_error", "C. Register an error code string inside the global sys.error_registry dictionary", "D. Instantiate the BaseException class directly with an error message parameter"],
            "correct_slot": 0,
            "explanation": "Custom exceptions in Python are implemented by creating a class that derives from Exception (or one of its standard subclasses). This ensures the custom error can be caught using standard try-except syntax."
        }
    ],
    "multithreading": [
        {
            "question": "In Python's threading module, which method must be invoked on a Thread object to begin its concurrent execution?",
            "options": ["A. start()", "B. run()", "C. execute()", "D. launch()"],
            "correct_slot": 0,
            "explanation": "Calling thread.start() creates and initializes a new system thread of control and automatically invokes the thread's run() method in that separate thread. Calling run() directly merely executes the code sequentially in the current thread without concurrency."
        },
        {
            "question": "What is the primary purpose of calling thread.join() in a Python multithreaded application?",
            "options": ["A. To block the calling thread until the target thread terminates execution", "B. To merge the memory spaces of two distinct processes into a shared heap", "C. To immediately force the target thread to abort and terminate", "D. To attach a new worker thread to an active thread pool"],
            "correct_slot": 0,
            "explanation": "thread.join() synchronizes thread execution by blocking the calling thread (often the main thread) until the target thread finishes execution. This prevents the program from progressing or exiting before worker threads complete."
        },
        {
            "question": "How does threading.Lock protect shared resources from race conditions in Python?",
            "options": ["A. By enforcing mutual exclusion so that only one thread can execute a critical section at a time", "B. By automatically duplicating shared memory so each thread has a private copy", "C. By forcing background threads to execute with real-time kernel priority", "D. By disabling all context switching until the thread finishes execution"],
            "correct_slot": 0,
            "explanation": "A threading.Lock enforces mutual exclusion using acquire() and release() (or a 'with lock:' context manager). Only one thread can acquire the lock at a time, ensuring that shared mutable data is not corrupted by simultaneous writes."
        },
        {
            "question": "Why does standard CPython multithreading not achieve multicore speedup for CPU-bound computational workloads?",
            "options": ["A. Because the Global Interpreter Lock (GIL) restricts Python bytecode execution to a single thread at a time", "B. Because the operating system refuses to allocate more than one core to Python processes", "C. Because threads cannot allocate memory from the global heap", "D. Because thread creation in Python is strictly simulated through software polling"],
            "correct_slot": 0,
            "explanation": "In standard CPython, the Global Interpreter Lock (GIL) is a mutex that prevents multiple native threads from executing Python bytecodes simultaneously. While multithreading provides significant throughput for I/O-bound tasks, CPU-bound parallelism requires the multiprocessing module."
        }
    ],
    "turtle": [
        {
            "question": "In Python's turtle graphics module, which command moves the turtle forward along its current heading by a specified distance?",
            "options": ["A. forward(distance)", "B. step(distance)", "C. move(distance)", "D. advance(distance)"],
            "correct_slot": 0,
            "explanation": "turtle.forward(distance) (or turtle.fd(distance)) advances the turtle by the specified number of units in its current direction, drawing a visible line along its path if the pen is down. Methods like step or move do not exist in the turtle module."
        },
        {
            "question": "Which pair of methods in Python's turtle module is used to fill an enclosed geometric shape with the active fill color?",
            "options": ["A. begin_fill() and end_fill()", "B. start_color() and stop_color()", "C. fill_on() and fill_off()", "D. open_fill() and close_fill()"],
            "correct_slot": 0,
            "explanation": "Calling begin_fill() before tracing a closed geometric boundary and end_fill() immediately after completing the shape instructs the turtle renderer to fill the interior area with the current fillcolor()."
        },
        {
            "question": "In Python turtle graphics, how do you move the turtle to a new coordinate without drawing a line on the canvas?",
            "options": ["A. Call penup() before moving, then call pendown() to resume drawing", "B. Set the pencolor to 'transparent' and move forward", "C. Decrease the turtle speed to 0 and invoke jump()", "D. Toggle the canvas visibility flag using screen.hide()"],
            "correct_slot": 0,
            "explanation": "turtle.penup() (or up()) lifts the drawing pen off the canvas so that subsequent movements do not produce lines. Calling turtle.pendown() (or down()) places the pen back onto the canvas to resume drawing."
        }
    ],
    "pillow": [
        {
            "question": "In the PIL/Pillow library, which method and mode parameter are used to convert a color RGB image into a single-channel grayscale image?",
            "options": ["A. image.convert('L')", "B. image.to_grayscale()", "C. image.filter('GRAY')", "D. image.set_channels(1)"],
            "correct_slot": 0,
            "explanation": "The convert('L') method converts image pixels to 8-bit grayscale using standard luminance coefficients (0.299 R + 0.587 G + 0.114 B). Methods like to_grayscale or set_channels are not defined on Pillow Image instances."
        },
        {
            "question": "Which Pillow Image attribute returns a tuple containing the width and height of an image in pixels?",
            "options": ["A. image.size", "B. image.dimensions", "C. image.resolution", "D. image.shape"],
            "correct_slot": 0,
            "explanation": "In Pillow, image.size returns a 2-tuple (width, height) representing the image's dimensions in pixels. In contrast, image.shape is used in NumPy, not native Pillow."
        },
        {
            "question": "Which Pillow method is used to resize an existing image to new pixel dimensions specified as a (width, height) tuple?",
            "options": ["A. image.resize((width, height))", "B. image.scale((width, height))", "C. image.reshape((width, height))", "D. image.transform_size((width, height))"],
            "correct_slot": 0,
            "explanation": "image.resize((width, height)) returns a resized copy of the image conforming to the specified dimensions. Pillow uses resize(), whereas scale() and reshape() are not part of the standard Pillow Image API."
        }
    ],
    "csv": [
        {
            "question": "When reading tabular data with Python's standard csv module, which class provides an iterator that returns each row as a dictionary mapped by header names?",
            "options": ["A. csv.DictReader", "B. csv.reader", "C. csv.DictParser", "D. csv.MapReader"],
            "correct_slot": 0,
            "explanation": "csv.DictReader reads rows as Python dictionaries where keys correspond to column names defined in the first header row. In contrast, csv.reader returns rows as simple lists of string tokens."
        },
        {
            "question": "How does Python's csv.writer write a list of values as a single formatted row into an open CSV file?",
            "options": ["A. writer.writerow(row_list)", "B. writer.insert_line(row_list)", "C. writer.write_record(row_list)", "D. writer.append_row(row_list)"],
            "correct_slot": 0,
            "explanation": "The writerow(row_data) method formats an iterable of fields using the configured delimiter (defaulting to comma) and writes it as a single line into the underlying file object."
        }
    ],
    "inheritance": [
        {
            "question": "In Python, which built-in function is used inside a derived class method to delegate execution to the parent class implementation?",
            "options": ["A. super()", "B. parent()", "C. base()", "D. inherit()"],
            "correct_slot": 0,
            "explanation": "super() returns a proxy object that delegates method calls to parent or sibling classes according to Python's Method Resolution Order (MRO), avoiding explicit hardcoded parent class names."
        },
        {
            "question": "What is method overriding in Python object-oriented programming?",
            "options": ["A. Redefining a method in a derived class that was already defined in its base class", "B. Defining multiple methods with the same name but different parameter types in one class", "C. Hiding private class attributes using double underscores", "D. Creating an alias for an existing method using variable assignment"],
            "correct_slot": 0,
            "explanation": "Method overriding occurs when a child class provides a specialized implementation of a method that is already defined in its parent class, enabling runtime polymorphism."
        }
    ],
    "polymorphism": [
        {
            "question": "In Python, which magic (dunder) method must be implemented to overload the addition operator (+) for custom class instances?",
            "options": ["A. __add__(self, other)", "B. __plus__(self, other)", "C. __sum__(self, other)", "D. __addition__(self, other)"],
            "correct_slot": 0,
            "explanation": "Python invokes __add__(self, other) whenever the binary + operator is used between two objects. Implementing this method allows custom types (such as ComplexNumber) to overload addition naturally."
        },
        {
            "question": "Which concept best describes polymorphism in Python?",
            "options": ["A. The ability of different classes to respond to the same method interface in class-specific ways", "B. The restriction of object attributes to private variable scopes", "C. The conversion of interpreted Python code into compiled machine code", "D. The execution of multiple tasks simultaneously across CPU cores"],
            "correct_slot": 0,
            "explanation": "Polymorphism ('many forms') allows different classes to implement methods with identical names and call signatures. Callers can invoke the method on any object conforming to the interface without knowing its concrete type."
        }
    ],
    "socket": [
        {
            "question": "In Python network programming, which socket method is called on a server TCP socket to wait for and accept an incoming client connection?",
            "options": ["A. accept()", "B. listen()", "C. connect()", "D. bind()"],
            "correct_slot": 0,
            "explanation": "server.accept() blocks execution until a client connects, returning a tuple (conn, address) where conn is a new socket object used to exchange data with the client. listen() enables connection acceptance, and connect() is used by clients."
        },
        {
            "question": "Which socket method and parameter are used to associate a server socket with a specific network interface address and port number?",
            "options": ["A. socket.bind((host, port))", "B. socket.attach((host, port))", "C. socket.assign((host, port))", "D. socket.register((host, port))"],
            "correct_slot": 0,
            "explanation": "socket.bind((host, port)) binds the socket to a specific local address and port tuple. This step is mandatory before a server socket can listen for incoming connections."
        }
    ],
    "abstract": [
        {
            "question": "Which module and decorator in Python's standard library are used to define abstract base classes and enforce method implementation?",
            "options": ["A. abc module and @abstractmethod", "B. abstract module and @virtual", "C. interface module and @override", "D. types module and @abstract"],
            "correct_slot": 0,
            "explanation": "Python provides the abc (Abstract Base Classes) module containing the ABC class and the @abstractmethod decorator. Subclasses of ABC cannot be instantiated until all @abstractmethod-decorated methods are overridden."
        }
    ],
    "oop": [
        {
            "question": "In Python object-oriented programming, what is the role of the '__init__' method inside a class definition?",
            "options": ["A. It acts as the constructor method that initializes instance attributes when a new object is created", "B. It compiles the class definition into Python bytecode", "C. It registers the class in the global garbage collection tracking table", "D. It deletes an object and frees its allocated heap memory"],
            "correct_slot": 0,
            "explanation": "The __init__ method is Python's instance initializer. When an object is instantiated (e.g. s = Student('Alice', 101)), Python automatically passes the newly created instance as 'self' to __init__ to set up instance attributes."
        }
    ]
}


def get_mcq_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, list[str], str, str]:
    variants = MCQ_REGISTRY.get(domain)
    if variants:
        entry = variants[index % len(variants)]
        q_text = entry["question"]
        raw_options = entry["options"]
        explanation = entry["explanation"]

        # Rotate options based on index so the correct answer slot alternates (A, B, C, D)
        target_slot = index % 4
        cleaned = [re.sub(r'^[A-D]\.\s*', '', opt) for opt in raw_options]
        correct_text = cleaned[entry["correct_slot"]]
        distractors = [cleaned[i] for i in range(len(cleaned)) if i != entry["correct_slot"]]

        slots = [None] * 4
        slots[target_slot] = correct_text
        d_idx = 0
        for i in range(4):
            if slots[i] is None:
                slots[i] = distractors[d_idx]
                d_idx += 1

        letters = ["A", "B", "C", "D"]
        options = [f"{letters[i]}. {slots[i]}" for i in range(4)]
        correct_option = options[target_slot]
        return q_text, options, correct_option, explanation

    # General Fallback using rotating varied questions
    general_mcq_variants = [
        (
            f"Which statement best characterizes the core operational role of {subtopic} within {topic}?",
            f"It provides the standard mechanisms and interfaces for executing {subtopic} operations in {topic}.",
            f"It completely bypasses all runtime safety and validation rules in {topic}.",
            f"It suppresses error reporting and forces unhandled crashes on minor warnings.",
            f"It restricts execution strictly to compile-time initialization without runtime state.",
            f"In {topic}, {subtopic} provides defined functional mechanisms for managing operations. The selected answer correctly identifies its role, whereas distractors describe safety bypass, error suppression, or invalid runtime restrictions."
        ),
        (
            f"When implementing or evaluating {subtopic} in {topic}, which operational principle applies?",
            f"It maintains structural consistency and enforces modular boundaries established for {subtopic}.",
            f"It delegates execution randomly among arbitrary unverified components.",
            f"It permanently locks all system memory buffers against read operations.",
            f"It executes instructions strictly in reverse chronological order.",
            f"When working with {subtopic} in {topic}, maintaining structural consistency and modular boundaries is essential. The distractors describe random delegation, memory starvation, or reversed execution."
        ),
        (
            f"What is a primary consideration when applying {subtopic} within the context of {topic}?",
            f"It ensures reliable state management and graceful handling of component boundaries.",
            f"It silently suppresses all diagnostic logging and telemetry data.",
            f"It forces the immediate termination of the host environment upon any non-critical event.",
            f"It allocates unmanaged memory directly without lifecycle cleanup.",
            f"Applying {subtopic} in {topic} requires reliable state management and boundary handling. The rejected choices propose unmonitored execution, sudden crashes, or memory leaks."
        ),
        (
            f"In {topic}, how does {subtopic} handle standard execution requirements?",
            f"It validates input parameters and coordinates task flow according to established system rules.",
            f"It overwrites existing persistent configurations automatically without confirmation.",
            f"It mandates continuous network socket connectivity even for purely local in-memory routines.",
            f"It bypasses transport protocols and writes directly to hardware firmware.",
            f"In {topic}, {subtopic} validates parameters and coordinates task flow systematically. Distractors suggest destructive overwrites, unnecessary network coupling, or hardware boundary violations."
        ),
    ]

    variant = general_mcq_variants[index % len(general_mcq_variants)]
    q_text = variant[0]
    correct_text = variant[1]
    distractors = [variant[2], variant[3], variant[4]]
    explanation = variant[5]

    target_slot = index % 4
    slots = [None] * 4
    slots[target_slot] = correct_text
    d_idx = 0
    for i in range(4):
        if slots[i] is None:
            slots[i] = distractors[d_idx]
            d_idx += 1
    letters = ["A", "B", "C", "D"]
    options = [f"{letters[i]}. {slots[i]}" for i in range(4)]
    correct_option = options[target_slot]
    return q_text, options, correct_option, explanation


# ==============================================================================
# MULTIPLE SELECT (MSQ) DATA
# ==============================================================================

MSQ_REGISTRY: dict[str, list[dict[str, Any]]] = {
    "exception": [
        {
            "keywords": ["handling", "try", "except", "finally"],
            "question": "Which of the following statements regarding exception handling in Python are correct? (Select all that apply.)",
            "statements": [
                "The finally block executes whether or not an exception was raised.",
                "Multiple except blocks can be chained to handle different exception types individually.",
                "The raise keyword is used to intentionally trigger an exception.",
                "A try block can exist on its own without needing either an except or finally block."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: finally executes unconditionally for cleanup, Python supports multiple except clauses for specific errors, and raise triggers exceptions explicitly. Option D is incorrect because a try block syntactically requires at least one except block or a finally block."
        },
        {
            "keywords": ["error", "hierarchy", "propagation", "chaining", "types"],
            "question": "Which of the following statements regarding Python exception hierarchy and propagation are correct? (Select all that apply.)",
            "statements": [
                "All standard built-in exceptions inherit directly or indirectly from BaseException.",
                "Custom application exceptions should inherit from the built-in Exception class.",
                "The 'from' keyword with raise allows exception chaining to preserve the original traceback.",
                "SyntaxError is a runtime error that can always be caught by a try block around the invalid code."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: BaseException is the root of the hierarchy, user exceptions should inherit from Exception, and 'raise ... from ...' establishes explicit exception chaining. Option D is false because SyntaxError occurs at parsing/compilation time before bytecode execution."
        }
    ],
    "multithreading": [
        {
            "keywords": ["thread", "creation", "gil", "threading"],
            "question": "Which of the following statements about multithreading in Python are correct? (Select all that apply.)",
            "statements": [
                "Threads within the same process share the same heap memory and global variables.",
                "Calling thread.join() blocks the calling thread until the target thread finishes execution.",
                "The Global Interpreter Lock (GIL) allows multiple native threads to execute Python bytecode simultaneously across multiple CPU cores.",
                "A threading.Lock provides acquire() and release() methods to synchronize access to shared data."
            ],
            "correct_indices": [0, 1, 3],
            "explanation": "Options A, B, and D are correct: threads share heap memory, join() coordinates thread termination, and Lock prevents race conditions. Option C is false because the GIL restricts bytecode execution to one thread at a time in CPython, preventing multicore parallel execution for CPU-bound Python tasks."
        },
        {
            "keywords": ["concurrency", "lock", "synchronization", "deadlock", "rlock"],
            "question": "Which of the following statements about thread synchronization and concurrency hazards in Python are correct? (Select all that apply.)",
            "statements": [
                "A race condition occurs when concurrent threads access and modify shared state without proper synchronization.",
                "The threading.RLock (re-entrant lock) allows the acquiring thread to re-enter a critical section multiple times.",
                "Python's multiprocessing module creates separate processes with distinct memory spaces to achieve multicore CPU parallelism.",
                "Deadlocks are completely impossible in Python multithreaded applications."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: concurrent shared memory access risks race conditions, RLock supports re-entrant acquisition, and multiprocessing bypasses the GIL for true CPU parallelism. Option D is false because multiple threads with conflicting lock-acquisition order can easily deadlock."
        }
    ],
    "turtle": [
        {
            "keywords": ["turtle", "commands", "navigation"],
            "question": "Which of the following operations are valid in Python's turtle graphics module? (Select all that apply.)",
            "statements": [
                "forward(distance) moves the turtle ahead by the specified number of pixels.",
                "penup() lifts the pen so movement does not leave a visible stroke on the canvas.",
                "begin_fill() and end_fill() enclose movement commands to fill a drawn shape with color.",
                "turtle.render_3d() converts the 2D canvas into a 3D ray-traced mesh."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct standard operations in Python's turtle library. Option D is false because turtle is strictly a 2D vector graphics educational library; render_3d does not exist."
        },
        {
            "keywords": ["graphical", "color", "drawing", "control"],
            "question": "Which of the following functions and settings control graphics rendering and events in Python's turtle module? (Select all that apply.)",
            "statements": [
                "screen.colormode(255) configures turtle to accept integer RGB values from 0 to 255.",
                "screen.tracer(0) disables automatic screen refreshes to optimize complex drawings.",
                "screen.onkey(callback, key) binds user keyboard input to custom handler functions.",
                "turtle.forward(-50) causes an irreversible fatal crash in the Python runtime."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are standard turtle controls: colormode allows 8-bit RGB color tuples, tracer(0) enables fast off-screen buffer rendering, and onkey handles keyboard events. Option D is false because negative forward distances simply move the turtle backward."
        }
    ],
    "pillow": [
        {
            "keywords": ["opening", "image opening", "properties", "format"],
            "question": "Which of the following statements about image processing with Pillow (PIL) are correct? (Select all that apply.)",
            "statements": [
                "Image.open() loads image metadata and lazily opens the specified image file.",
                "image.convert('L') converts a color RGB image into an 8-bit grayscale image.",
                "image.size returns a tuple containing (width, height) in pixels.",
                "Pillow stores raw image pixels directly in audio buffer memory."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: Image.open reads metadata, convert('L') transforms color channels to luminance, and size returns (width, height). Option D is absurd; images are stored in memory pixel buffers, not audio buffers."
        },
        {
            "keywords": ["manipulation", "saving", "filters", "resize"],
            "question": "Which of the following image manipulation operations are supported by Python's Pillow library? (Select all that apply.)",
            "statements": [
                "image.resize((width, height)) scales an image to new pixel dimensions.",
                "image.rotate(angle, expand=True) rotates an image while resizing the canvas to prevent clipping.",
                "ImageFilter.BLUR applies a spatial convolution blur filter to the image.",
                "Pillow automatically deletes the original image file from the hard drive whenever Image.open() is called."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct operations in Pillow: resize changes spatial dimensions, rotate with expand prevents cropping, and ImageFilter provides convolution kernels. Option D is absurd; Image.open reads image files without deleting them."
        }
    ],
    "csv": [
        {
            "keywords": ["reading", "data reading", "reader", "dictreader"],
            "question": "Which of the following statements regarding CSV file handling in Python are correct? (Select all that apply.)",
            "statements": [
                "csv.DictReader maps each row's data to a Python dictionary using header names as keys.",
                "The default delimiter for standard CSV files is the comma character (',').",
                "CSV files store binary executable instructions and compiled machine code.",
                "Handling missing values often requires checking for empty strings or None during parsing."
            ],
            "correct_indices": [0, 1, 3],
            "explanation": "Options A, B, and D are correct: DictReader parses rows into dictionaries, comma is the standard delimiter, and missing data must be checked defensively. Option C is incorrect because CSV is a plain-text tabular format, not a compiled binary executable."
        },
        {
            "keywords": ["writing", "data writing", "writer", "dictwriter"],
            "question": "Which of the following statements regarding writing and exporting CSV data in Python are correct? (Select all that apply.)",
            "statements": [
                "csv.writerows(rows) writes multiple data rows to a CSV file in a single call.",
                "csv.DictWriter requires specifying the fieldnames parameter during initialization.",
                "Opening files with newline='' prevents extraneous blank lines when writing CSVs on Windows.",
                "The csv module encrypts all generated files using 256-bit AES encryption by default."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct best practices: writerows handles batch row writes, DictWriter needs fieldnames for column mapping, and newline='' prevents double newline artifacts on Windows. Option D is false because CSV is plain unencrypted text."
        }
    ],
    "inheritance": [
        {
            "keywords": ["hierarchy", "class hierarchy", "oop"],
            "question": "Which of the following statements regarding inheritance in Python are correct? (Select all that apply.)",
            "statements": [
                "A derived class inherits attributes and methods defined in its parent base class.",
                "The super() function allows a derived class to invoke methods from its parent class.",
                "Python supports multiple inheritance where a subclass can have more than one parent class.",
                "A derived class is strictly prohibited from redefining or overriding methods of its parent."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are core principles of Python OOP: inheritance shares behavior, super() delegates to parents, and Python allows multiple inheritance. Option D is false because method overriding is an essential OOP feature enabling polymorphism."
        },
        {
            "keywords": ["overriding", "method overriding", "polymorphism", "super"],
            "question": "Which of the following statements about method resolution order (MRO) and super() in Python are correct? (Select all that apply.)",
            "statements": [
                "Python computes the Method Resolution Order (MRO) using the C3 linearization algorithm.",
                "The MRO of any class can be inspected at runtime via ClassName.__mro__.",
                "In multiple inheritance, super() delegates method execution to the next class in the MRO.",
                "Calling super() is strictly illegal inside a constructor method (__init__)."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: Python uses C3 linearization for MRO, exposes __mro__, and super() dynamically follows MRO for cooperative multiple inheritance. Statement D is false because super().__init__() is the standard way to initialize base class state."
        }
    ],
    "polymorphism": [
        {
            "keywords": ["operator", "operator overloading", "dunder"],
            "question": "Which of the following statements regarding polymorphism and operator overloading in Python are correct? (Select all that apply.)",
            "statements": [
                "Implementing __add__(self, other) overloads the addition operator (+) for custom classes.",
                "Polymorphism allows different classes to implement methods with the same name and interface.",
                "Implementing __str__(self) defines the user-friendly string representation when printing an object.",
                "Operator overloading in Python is restricted exclusively to built-in numeric primitives."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: dunder methods like __add__ and __str__ enable operator overloading and custom string conversion, and polymorphism allows uniform interfaces. Option D is false because custom user-defined classes can overload operators."
        },
        {
            "keywords": ["method overriding", "interface", "duck typing"],
            "question": "Which of the following statements about dunder methods and polymorphism in Python are correct? (Select all that apply.)",
            "statements": [
                "Implementing __len__(self) allows instances of a custom class to be passed to the len() function.",
                "Implementing __eq__(self, other) defines custom equality comparison behavior for the == operator.",
                "Polymorphic code in Python often relies on duck typing rather than explicit isinstance() type checking.",
                "Overloading operators in Python requires compiling C extension modules."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are core Python features: __len__ and __eq__ overload len() and ==, and duck typing enables flexible polymorphic design. Statement D is false because operator overloading is implemented purely in Python using special dunder methods."
        }
    ],
    "socket": [
        {
            "keywords": ["connection", "connection setup", "lifecycle", "tcp"],
            "question": "Which of the following statements regarding socket programming in Python are correct? (Select all that apply.)",
            "statements": [
                "A TCP server must call bind(), listen(), and accept() to establish client connections.",
                "The client socket calls connect((host, port)) to initiate a TCP connection with the server.",
                "Data transmitted across network sockets must be encoded into bytes (e.g. using encode('utf-8')).",
                "socket.SOCK_STREAM represents the connectionless UDP protocol."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: server setup requires bind/listen/accept, clients connect explicitly, and socket payloads are raw byte streams. Option D is false because SOCK_STREAM represents connection-oriented TCP, while SOCK_DGRAM represents UDP."
        },
        {
            "keywords": ["data transmission", "transmission", "sendall", "bytes"],
            "question": "Which of the following statements regarding network data transmission using Python sockets are correct? (Select all that apply.)",
            "statements": [
                "socket.sendall() continues transmitting until all data in the byte buffer has been sent or an error occurs.",
                "TCP is a byte-stream protocol that does not inherently preserve application-level message boundaries.",
                "Strings must be converted to bytes using methods like str.encode() before transmitting over network sockets.",
                "A single call to socket.recv(1024) is guaranteed to return exactly 1024 bytes every time."
            ],
            "correct_indices": [0, 1, 2],
            "explanation": "Options A, B, and C are correct: sendall handles complete buffer delivery, TCP streams have no built-in message delimiters, and network transport requires byte encoding. Statement D is false because recv returns whatever bytes are currently ready up to the maximum buffer size."
        }
    ]
}


def get_multiple_select_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, list[str], list[str], str, str]:
    variants = MSQ_REGISTRY.get(domain)
    if variants:
        sub_lower = (subtopic or "").lower()
        matched = None
        for v in variants:
            if any(kw in sub_lower for kw in v.get("keywords", [])):
                matched = v
                break
        if matched is None:
            matched = variants[(index // 8) % len(variants)]
        entry = matched
        q_text = entry["question"]
        statements = entry["statements"]
        correct_indices = entry["correct_indices"]
        explanation = entry["explanation"]

        letters = ["A", "B", "C", "D"]
        options = [f"{letters[i]}. {statements[i]}" for i in range(4)]
        correct_options = [options[i] for i in correct_indices]
        correct_answer = "; ".join(correct_options)
        return q_text, options, correct_options, correct_answer, explanation

    # General Fallback
    fallback_msqs = [
        (
            f"Which of the following statements regarding {subtopic} in {topic} are correct? (Select all that apply.)",
            [
                f"It enforces defined execution logic and manages component state in {topic}.",
                f"It adheres to architectural interfaces and modular constraints established for {subtopic}.",
                f"It completely disables error validation and executes without verifying state.",
                f"It isolates functional concerns to prevent localized failures from crashing the system."
            ],
            [0, 1, 3],
            f"In {topic}, {subtopic} provides structured execution, maintains modularity, and isolates component failures. Statements A, B, and D are valid principles in {subject}. Statement C is incorrect because error validation is preserved."
        ),
        (
            f"Which operational properties and design considerations apply to {subtopic} within {topic}? (Select all that apply.)",
            [
                f"It coordinates resource allocation and validates operational preconditions in {topic}.",
                f"It provides structured error handling to intercept exceptional conditions gracefully.",
                f"It mandates hardcoded arbitrary global memory addresses across all platforms.",
                f"It simplifies integration and unit testing by decoupling implementation concerns."
            ],
            [0, 1, 3],
            f"Applying {subtopic} in {topic} requires validating preconditions, graceful error recovery, and modular decoupling. Statements A, B, and D are correct for {subject}. Statement C is false as hardcoded memory addresses violate portability."
        ),
    ]
    fb = fallback_msqs[index % len(fallback_msqs)]
    q_text, statements, correct_indices, explanation = fb[0], fb[1], fb[2], fb[3]
    letters = ["A", "B", "C", "D"]
    options = [f"{letters[i]}. {statements[i]}" for i in range(4)]
    correct_options = [options[i] for i in correct_indices]
    correct_answer = "; ".join(correct_options)
    return q_text, options, correct_options, correct_answer, explanation


# ==============================================================================
# TRUE / FALSE DATA
# ==============================================================================

TRUE_FALSE_REGISTRY: dict[str, list[tuple[str, bool, str]]] = {
    "exception": [
        (
            "In Python, the finally block is guaranteed to execute regardless of whether an exception was raised or handled.",
            True,
            "The finally block always runs when exiting a try statement in Python, ensuring deterministic cleanup of system resources."
        ),
        (
            "In Python, an unhandled exception will be silently ignored without terminating program execution.",
            False,
            "Unhandled exceptions in Python propagate up the call stack until reaching the top level, where they print a traceback and terminate execution."
        )
    ],
    "multithreading": [
        (
            "Calling thread.join() in Python causes the calling thread to wait until the target worker thread completes execution.",
            True,
            "thread.join() synchronizes thread termination by blocking the caller until the worker thread exits."
        ),
        (
            "In CPython, multithreading achieves true parallel execution across multiple CPU cores for CPU-bound tasks.",
            False,
            "Because of CPython's Global Interpreter Lock (GIL), only one thread executes Python bytecode at a time, limiting multicore speedup for CPU-bound code."
        )
    ],
    "turtle": [
        (
            "In Python's turtle module, turtle.penup() lifts the drawing cursor so that moving does not draw a line on the canvas.",
            True,
            "penup() disengages the drawing pen, allowing the turtle to reposition without producing strokes on the canvas."
        ),
        (
            "The turtle module in Python can only draw straight lines and cannot draw curved arcs or circles.",
            False,
            "The turtle module provides the circle(radius) function and heading adjustments specifically to draw circles, arcs, and curved shapes."
        )
    ],
    "pillow": [
        (
            "In Pillow, calling image.convert('L') converts a three-channel RGB image into a single-channel grayscale image.",
            True,
            "convert('L') transforms color channels into 8-bit luminance grayscale pixels using standard weighted channel coefficients."
        ),
        (
            "Pillow requires an active network socket connection to open and read local image files on disk.",
            False,
            "Pillow operates directly on local filesystem paths or byte streams; it does not require network socket connectivity."
        )
    ],
    "csv": [
        (
            "Python's csv.DictReader maps row data to dictionaries using the column headers defined in the first line of the file.",
            True,
            "DictReader parses the initial line as dictionary field names, allowing subsequent rows to be accessed by column name."
        ),
        (
            "A standard CSV file must always be compiled into binary machine bytecode before Python can parse it.",
            False,
            "CSV files are plain-text formatted records separated by delimiters and are parsed directly without compilation."
        )
    ],
    "inheritance": [
        (
            "In Python, the super() function allows a derived class to invoke initializers and methods defined in its parent class.",
            True,
            "super() delegates attribute and method lookup to parent classes according to the Method Resolution Order (MRO)."
        ),
        (
            "In Python, a subclass can only inherit from a single parent class and cannot implement multiple inheritance.",
            False,
            "Python natively supports multiple inheritance, allowing a class to inherit from two or more parent classes simultaneously."
        )
    ],
    "polymorphism": [
        (
            "Implementing the __add__() dunder method in a custom Python class allows instances of that class to be added using the '+' operator.",
            True,
            "The binary + operator delegates directly to __add__(self, other), enabling operator overloading for custom types."
        ),
        (
            "In Python, operator overloading permanently alters the behavior of operators for built-in integer and string types.",
            False,
            "Operator overloading applies only to the custom classes in which the dunder methods are defined; built-in types remain unchanged."
        )
    ],
    "socket": [
        (
            "In Python socket programming, a server TCP socket must call listen() before it can accept incoming client connections.",
            True,
            "listen() puts the TCP socket into passive mode, enabling it to queue incoming connection requests for accept()."
        ),
        (
            "String messages sent through Python network sockets do not need to be encoded into bytes before transmission.",
            False,
            "Network sockets transmit raw byte sequences; string data must be encoded into bytes (e.g. message.encode('utf-8')) before sending."
        )
    ]
}


def get_true_false_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, list[str], str, str, str]:
    variants = TRUE_FALSE_REGISTRY.get(domain)
    if variants:
        entry = variants[index % len(variants)]
        q_text = entry[0]
        is_true = entry[1]
        explanation = entry[2]
        options = ["True", "False"]
        correct_option = "True" if is_true else "False"
        return q_text, options, correct_option, correct_option, explanation

    # General Fallback
    is_true = (index % 2 == 0)
    if is_true:
        q_text = f"In {topic}, {subtopic} provides defined operational mechanisms for coordinating execution and maintaining state consistency."
        explanation = f"In {topic}, {subtopic} establishes structured logic and preserves consistency across related components in {subject}."
    else:
        q_text = f"In {topic}, {subtopic} completely eliminates the necessity for input validation and error checking."
        explanation = f"In {topic}, {subtopic} does not remove the need for error checking; input validation and defensive programming remain essential."

    options = ["True", "False"]
    correct_option = "True" if is_true else "False"
    return q_text, options, correct_option, correct_option, explanation


# ==============================================================================
# SHORT ANSWER DATA
# ==============================================================================

SHORT_ANSWER_REGISTRY: dict[str, list[tuple[str, str, str]]] = {
    "exception": [
        (
            "What is the fundamental difference between except and finally blocks in Python exception handling?",
            "An except block executes only when an exception matching its specified type is raised in the try block, allowing the program to recover. In contrast, a finally block executes unconditionally upon leaving the try construct—whether an exception occurred, was handled, or remained unhandled—ensuring critical resource cleanup.",
            "This question assesses the essential distinction between conditional error handling (except) and guaranteed resource reclamation (finally)."
        ),
        (
            "What is the purpose of the 'raise' keyword in Python?",
            "The 'raise' keyword is used to explicitly trigger an exception at a specific point in execution. It can be used to raise built-in exceptions (e.g. raise ValueError('Invalid value')), trigger custom domain exceptions, or re-raise an active exception inside an except block.",
            "Understanding 'raise' is vital for defensive programming and signaling invalid runtime states."
        )
    ],
    "multithreading": [
        (
            "Why must thread.start() be called instead of thread.run() when starting a thread in Python?",
            "Calling thread.start() allocates system resources and launches a new OS thread of control that executes the thread's run() method concurrently. Calling thread.run() directly executes the method sequentially within the current thread, completely bypassing concurrent execution.",
            "This question tests knowledge of thread lifecycle initialization versus standard sequential method dispatch."
        ),
        (
            "What is a race condition in multithreaded programming and how is it resolved in Python?",
            "A race condition occurs when multiple threads concurrently read and modify shared mutable memory without synchronization, leading to corrupted state dependent on thread timing. In Python, it is resolved using threading.Lock, where threads acquire a mutual-exclusion lock before accessing critical sections.",
            "Focuses on shared-state concurrency hazards and synchronization primitives."
        )
    ],
    "turtle": [
        (
            "How do penup() and pendown() control drawing behavior in Python's turtle graphics?",
            "turtle.penup() lifts the virtual pen off the canvas so that subsequent movement commands (such as forward() or goto()) change the turtle's position without drawing lines. turtle.pendown() places the pen back onto the canvas so that movements trace visible strokes.",
            "Tests fundamental movement and drawing state control in the turtle graphics environment."
        )
    ],
    "pillow": [
        (
            "What occurs when image.convert('L') is called on an RGB image in Pillow?",
            "image.convert('L') transforms a three-channel (Red, Green, Blue) color image into a single-channel 8-bit grayscale image. Each pixel's grayscale intensity is computed using standard luminance weighting (0.299*R + 0.587*G + 0.114*B), producing values from 0 (black) to 255 (white).",
            "Evaluates understanding of color-space transformations and pixel channel reduction in digital image processing."
        )
    ],
    "csv": [
        (
            "What advantage does csv.DictReader provide over standard csv.reader in Python?",
            "csv.DictReader maps each data row to a Python dictionary using the column headers from the first row as keys. This makes code more readable and resilient to column order changes, whereas csv.reader yields rows as raw index-based lists of strings.",
            "Tests knowledge of structured tabular data parsing and defensive data access patterns."
        )
    ],
    "inheritance": [
        (
            "What is the role of super() in Python class inheritance?",
            "super() returns a proxy object that delegates method and attribute calls to parent or sibling classes according to Python's Method Resolution Order (MRO). It is commonly used as super().__init__(...) to initialize parent class attributes without hardcoding base class names.",
            "Assesses understanding of object-oriented reuse, constructor chaining, and cooperative inheritance."
        )
    ],
    "polymorphism": [
        (
            "How does Python implement operator overloading for custom user-defined classes?",
            "Python implements operator overloading through special double-underscore ('dunder') methods. When an operator is evaluated (such as c1 + c2), Python translates it into a method call on the left operand (c1.__add__(c2)). Implementing these methods allows custom classes to define operator behavior.",
            "Evaluates understanding of Python's data model and operator-to-method dispatch mechanisms."
        )
    ],
    "socket": [
        (
            "What is the difference between bind() and connect() in Python socket programming?",
            "bind() is called by a server socket to associate itself with a specific local IP address and port number on which it will listen for incoming requests. connect() is called by a client socket to initiate a TCP connection with a remote server listening at a given address and port.",
            "Tests the foundational distinction between passive server endpoint binding and active client connection initiation."
        )
    ]
}


def get_short_answer_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, str, str]:
    variants = SHORT_ANSWER_REGISTRY.get(domain)
    if variants:
        entry = variants[index % len(variants)]
        return entry[0], entry[1], entry[2]

    # General Fallback
    q_text = f"What is the primary role and operational mechanism of {subtopic} in {topic}?"
    answer = f"In {topic}, {subtopic} provides defined functional mechanisms for coordinating operations and maintaining consistent runtime state. It encapsulates component data, validates parameters, and integrates with surrounding modules in {subject}."
    explanation = f"This question tests essential understanding of {subtopic} within {topic}, emphasizing structured execution and modular design principles."
    return q_text, answer, explanation


# ==============================================================================
# DESCRIPTIVE DATA
# ==============================================================================

DESCRIPTIVE_REGISTRY: dict[str, list[dict[str, Any]]] = {
    "exception": [
        {
            "keywords": ["handling", "try", "except", "else", "finally"],
            "question": "Discuss the exception handling architecture in Python. Explain the operational roles and execution flow of try, except, else, and finally blocks, and describe how custom exceptions are created and raised in production applications.",
            "model_answer": (
                "Exception handling in Python provides a structured and resilient framework for intercepting and managing runtime errors, ensuring that unexpected anomalies do not cause abnormal program termination. The foundational construct is organized around try, except, else, and finally blocks, each fulfilling a distinct role in the execution lifecycle. Statements that may potentially raise runtime errors are isolated within the try block. If an error occurs during execution, flow immediately ceases within the try block and transfers directly to the matching except clause, allowing the application to recover gracefully, log diagnostic telemetry, or notify upstream callers.\n\n"
                "The else and finally blocks govern post-handling execution and guaranteed cleanup. The else block executes solely when the try block completes without encountering any exceptions, maintaining a clean architectural separation between standard processing logic and error-handling routines. Conversely, the finally block executes unconditionally upon leaving the construct, whether an exception occurred, was handled, or propagated unhandled. This unconditional guarantee makes the finally block indispensable for releasing critical system resources, including closing open file handles, terminating database connections, or releasing synchronization locks.\n\n"
                "Beyond the standard library's built-in exceptions, robust Python applications define domain-specific custom exceptions to represent meaningful error conditions. Custom exceptions are declared by subclassing Python's standard Exception base class, ensuring compatibility with standard exception propagation mechanisms. Once defined, instances of these custom exceptions are raised explicitly at runtime using the raise statement, enabling defensive validation, clear error boundaries, and self-documenting codebases."
            ),
        },
        {
            "keywords": ["error", "hierarchy", "propagation", "chaining", "types"],
            "question": "Analyze Python's built-in exception hierarchy, exception propagation mechanisms, and exception chaining. Discuss why catching generic exceptions like BaseException is considered an anti-pattern.",
            "model_answer": (
                "Python organizes all exception classes into a strict single-inheritance hierarchy rooted at BaseException. Direct subclasses of BaseException include system-level events such as SystemExit, KeyboardInterrupt, and GeneratorExit, while all standard, recoverable runtime errors inherit from the Exception base class. When an exception is raised, Python inspects the active call stack, searching backward through enclosing execution frames until it finds a matching except block. If no handler matches, Python terminates the thread and prints a detailed traceback identifying the propagation path.\n\n"
                "Modern Python provides explicit exception chaining using the from clause with the raise statement, preserving contextual debugging information when translating low-level errors into high-level domain exceptions. For example, catching a low-level sqlite3.OperationalError and executing raise DatabaseQueryError from err automatically attaches the original exception to the __cause__ attribute of the new exception. This technique preserves the root-cause traceback while presenting a clean, abstracted interface to upstream consumers.\n\n"
                "Indiscriminate exception handling, such as using bare except clauses or catching BaseException directly, is a critical anti-pattern in software engineering. Because BaseException includes KeyboardInterrupt and SystemExit, catching it indiscriminately prevents users from terminating the program via terminal interrupt signals and inhibits graceful process shutdown. Best practices mandate catching specific, anticipated exception subclasses, ensuring that unexpected defects fail fast and leave actionable diagnostic traces."
            ),
        },
        {
            "keywords": ["recovery", "context", "resource", "cleanup", "with", "manager", "mechanisms"],
            "question": "Examine error recovery strategies and resource management in Python. Contrast traditional try-finally error handling with the Context Manager protocol using the with statement.",
            "model_answer": (
                "Effective error recovery in Python requires ensuring that shared system resources are reliably reclaimed even when catastrophic runtime failures occur. Traditionally, developers enforced resource reclamation using try-finally constructs, placing critical cleanup calls like file.close() or socket.close() inside the finally block. While functionally effective, deeply nested try-finally constructs introduce visual clutter, increase cyclomatic complexity, and elevate the risk of subtle resource leaks if cleanup logic itself raises secondary exceptions.\n\n"
                "To establish a cleaner, more Pythonic paradigm, Python introduced the Context Manager protocol via the with statement. A context manager is any class that implements the special dunder methods __enter__ and __exit__. Upon entering the with block, the __enter__ method executes to initialize and acquire the target resource, returning an object bound to the optional as target. Upon leaving the block—whether through normal completion, an early return statement, or an unhandled exception—the __exit__ method executes automatically to release the resource.\n\n"
                "The __exit__ method receives the exception type, value, and traceback as arguments if an error occurred during execution. If the method returns True, Python suppresses the active exception, allowing execution to resume normally; otherwise, the exception propagates up the call stack after cleanup completes. By encapsulating allocation and deallocation within cohesive classes or using the contextlib.contextmanager generator decorator, developers achieve deterministic resource safety, eliminate boilerplate, and improve code maintainability."
            ),
        },
    ],
    "multithreading": [
        {
            "keywords": ["creation", "thread", "threading", "lifecycle", "gil"],
            "question": "Discuss multithreading architecture in Python using the threading module. Explain thread creation, lifecycle states, and analyze the impact of the Global Interpreter Lock (GIL) on performance.",
            "model_answer": (
                "Multithreading in Python enables concurrent execution of multiple threads of control within a single process, sharing the same address space and memory heap. The standard library provides the threading module to create and orchestrate threads. Developers instantiate worker threads using threading.Thread, specifying a callable target function and arguments, and initiate execution by calling thread.start(). Invoking start() requests a new operating system thread from the kernel and schedules the thread's run() method, whereas calling run() directly merely executes the method synchronously within the calling thread without concurrency.\n\nThe thread lifecycle encompasses several distinct operational states, from creation and runnable scheduling to blocked waiting and termination. Calling thread.join() allows the main thread to synchronize with worker threads, blocking until the designated worker finishes executing. Furthermore, threads can be marked as daemon threads by setting daemon=True before starting them, indicating that the Python interpreter is free to exit without waiting for background daemon tasks to complete.\n\nExecution throughput in standard CPython is fundamentally governed by the Global Interpreter Lock (GIL), a process-level mutual-exclusion lock that permits only one native thread to execute Python bytecode at any given moment. Consequently, multithreading does not achieve multicore parallel speedup for CPU-bound computational tasks such as image manipulation or numerical simulations. However, multithreading delivers substantial performance gains for I/O-bound operations, including network communication, database querying, and file ingestion, where threads yield the GIL while awaiting external responses."
            ),
        },
        {
            "keywords": ["concurrency", "lock", "synchronization", "deadlock", "rlock"],
            "question": "Examine thread synchronization primitives and race conditions in Python multithreaded applications. Explain how Locks and RLocks prevent race conditions, and discuss strategies for avoiding deadlocks.",
            "model_answer": (
                "Because threads within a Python process share the same global state and mutable memory structures, concurrent read-modify-write operations can corrupt shared data through race conditions. A race condition arises when the timing or interleaving of thread execution determines the final outcome, resulting in unpredictable and non-deterministic behavior. For instance, incrementing a shared counter consists of three distinct bytecode operations: reading the current value, incrementing the integer, and writing the result back. If a thread switch occurs mid-sequence, updates are silently overwritten and lost.\n\nTo ensure thread safety, Python provides the threading.Lock primitive, which enforces mutual exclusion around critical sections. A thread requests access using lock.acquire() and relinquishes it using lock.release(). Using the lock as a context manager via with lock: is recommended, as it guarantees deterministic release even if an exception occurs within the critical section. For scenarios where a single thread must re-enter a critical section multiple times (such as in recursive functions or nested method calls), the threading.RLock (re-entrant lock) tracks ownership and recursion depth, preventing self-deadlock.\n\nA deadlock occurs when two or more threads are permanently blocked, each waiting to acquire a lock held by the other in a circular dependency. Deadlocks cripple system availability and are difficult to reproduce. Software engineers prevent deadlocks by enforcing strict global lock-acquisition ordering across all components, using timeout parameters during acquisition attempts, and minimizing lock holding duration by keeping critical sections as short and focused as possible."
            ),
        },
        {
            "keywords": ["synchronization", "pool", "executor", "concurrent", "queue"],
            "question": "Analyze concurrent task orchestration in Python using thread pools and thread-safe queues. Compare low-level thread spawning with concurrent.futures.ThreadPoolExecutor.",
            "model_answer": (
                "Managing large numbers of concurrent tasks by manually spawning individual threading.Thread instances introduces severe performance overhead, including excessive thread-creation latency, high memory consumption per thread stack, and operating system scheduling contention. In enterprise software systems, scalable concurrent architectures rely on thread pooling and decoupled producer-consumer communication channels.\n\nThe concurrent.futures module provides ThreadPoolExecutor, a high-level abstraction that maintains a pre-allocated pool of worker threads. Rather than managing thread lifecycles manually, applications submit tasks using executor.submit() or batch collections via executor.map(). The submit() method immediately returns a Future object representing the eventual computation result. Callers can inspect future.done(), attach completion callbacks via add_done_callback(), or retrieve results synchronously using future.result(), which seamlessly unrolls and re-raises any exception raised within the worker thread.\n\nFor decoupled producer-consumer architectures, the queue.Queue module provides a thread-safe, synchronized FIFO data structure with built-in locking and condition signaling. Producer threads safely deposit work items using queue.put(), while consumer worker threads retrieve tasks using queue.get(), blocking when the queue is empty. Once a task is processed, consumers signal task_done(), allowing the coordinating thread to call queue.join() to block until all queued items are fully resolved. This pattern decouples task generation from execution, smooths workload spikes, and eliminates race conditions without manual lock management."
            ),
        },
    ],
    "turtle": [
        {
            "keywords": ["turtle", "commands", "coordinate", "canvas", "navigation"],
            "question": "Explain the architecture and coordinate geometry of Python's turtle graphics module. Describe screen initialization, coordinate systems, pen dynamics, and navigation commands.",
            "model_answer": (
                "Python's turtle module provides an interactive vector-drawing canvas modeled on Seymour Papert's Logo programming environment. The graphics subsystem initializes a graphical window via turtle.Screen() and binds drawing tools via turtle.Turtle(). The drawing surface operates on a two-dimensional Cartesian plane whose origin (0, 0) is situated at the exact center of the screen, with the positive X-axis extending to the right and the positive Y-axis extending upward. The turtle cursor maintains an active spatial position (x, y) and an angular heading measured in degrees, defaulting to 0 degrees facing east.\n\nMovement and navigation are governed by direct geometric primitives. The turtle advances or retreats along its current trajectory using forward(distance) and backward(distance), while right(angle) and left(angle) rotate the heading clockwise and counterclockwise. Precise coordinate relocation is achieved using goto(x, y) or setpos(x, y), and the heading can be snapped directly using seth(angle). To measure and verify spatial geometry, functions such as position(), xcor(), ycor(), and distance(target_x, target_y) return real-time positional telemetry.\n\nThe drawing state is controlled through pen dynamics. Calling turtle.penup() lifts the virtual pen off the virtual paper, allowing the turtle to navigate to new coordinates without leaving visible marks. Calling turtle.pendown() restores the drawing state so subsequent movements render visible lines. Pen visual styling is configured using pensize(width) to adjust stroke thickness and pencolor(color) to set the stroke color, supporting standard color names and RGB tuples. Together, these primitives allow programmatic creation of complex geometric illustrations."
            ),
        },
        {
            "keywords": ["graphical", "drawing", "geometric", "shapes", "polygon"],
            "question": "Discuss algorithmic drawing techniques in Python turtle graphics. Explain how iterative loops and mathematical calculations generate regular polygons, spirals, and filled geometric figures.",
            "model_answer": (
                "Algorithmic drawing in turtle graphics combines mathematical principles of Euclidean geometry with iterative control structures to produce complex visual patterns. The construction of any regular polygon with n equal sides relies on the exterior angle theorem, where the turtle traverses a side length and rotates by an exterior angle equal to 360 divided by n. By enclosing this forward-turn sequence within a for-loop that repeats n times, a single parameterized function can construct equilateral triangles, squares, hexagons, or arbitrary n-sided polygons with mathematical precision.\n\nTo generate organic or compound geometric curves, algorithms incrementally modify navigational parameters during iteration. For example, logarithmic spirals and Archimedean spirals are constructed by incrementing the forward step size or modulating the turning angle on each successive loop iteration. Similarly, the turtle.circle(radius, extent) function approximates circular arcs and complete circles by breaking curvature into a sequence of microscopic linear segments and minute turning steps, balancing visual smoothness with computational efficiency.\n\nFilling closed geometric shapes requires managing the filling state machine. Before tracing the boundary of a target figure, the program calls turtle.begin_fill() to mark the starting vertex of the closed polygon. Once the boundary traversal loop completes and the turtle returns to or encloses the starting region, calling turtle.end_fill() causes the graphics engine to scan the interior contour and fill it with the active fillcolor. Managing begin_fill and end_fill pairing ensures correct rasterization and avoids visual artifacts in complex geometric layouts."
            ),
        },
        {
            "keywords": ["color", "control", "event", "animation", "interactive"],
            "question": "Analyze event-driven interaction, color modes, and performance optimization in Python's turtle graphics module. Explain how keyboard event listeners and tracer settings operate.",
            "model_answer": (
                "Beyond static procedural drawing, Python's turtle graphics framework supports interactive, event-driven applications and animated simulations. The turtle.Screen() object acts as the central event dispatcher. Interactive input is configured by binding callback functions to specific keyboard strokes or mouse actions using screen.onkey(callback, key) and screen.onclick(callback). Calling screen.listen() transitions the window into an active listening state, capturing hardware input events and dispatching them to registered handler routines without blocking program execution.\n\nColor management in the turtle subsystem accommodates both simple named string values and precise numerical color spaces. By default, the graphics engine interprets color parameters as normalized floats between 0.0 and 1.0. By invoking screen.colormode(255), developers configure the environment to accept standard 8-bit integer RGB tuples ranging from 0 to 255. This enables dynamic color gradients, procedural shading, and algorithmic color cycling by mapping mathematical sine waves or loop indices directly to RGB color components.\n\nComplex drawings and multi-agent animations can experience severe visual lag if rendered segment-by-segment at standard speeds. To optimize rendering throughput, the turtle engine provides screen.tracer(0), which completely disables automatic screen refreshes. Movements, pen strokes, and rotations execute instantaneously in an in-memory buffer without redrawing the physical canvas. The application then triggers visual updates explicitly at defined intervals using screen.update(), eliminating flicker and delivering smooth, high-frame-rate animation."
            ),
        },
    ],
    "csv": [
        {
            "keywords": ["reading", "data reading", "reader", "dictreader", "ingestion"],
            "question": "Discuss tabular data ingestion in Python using the csv module. Contrast index-based parsing via csv.reader with dictionary-based parsing via csv.DictReader, evaluating code maintainability and schema evolution.",
            "model_answer": (
                "Comma-Separated Values (CSV) is a foundational text-based tabular format widely utilized across data engineering and scientific computing. In Python, the built-in csv module provides robust tools for streaming and parsing delimited files without requiring external third-party dependencies. File reading begins with standard file handle acquisition using the open() built-in with newline='' specified, preventing erroneous line-ending translations across differing operating systems.\n\nThe csv.reader object parses raw text lines into ordered lists of strings, relying on positional indexing to access fields. While computationally fast and memory-efficient for fixed schemas, index-based access is fragile in production environments. Any upstream modification to column ordering or header layout silently shifts data fields, causing subtle corruption or runtime casting errors downstream.\n\nTo overcome these maintainability challenges, Python provides csv.DictReader, which reads the initial row as a header dictionary key mapping and yields subsequent rows as standard dictionary structures. This key-value association significantly improves code readability, decouples business logic from physical column offsets, and gracefully accommodates new optional columns. DictReader establishes an elegant abstraction layer for robust data ingestion pipelines."
            ),
        },
        {
            "keywords": ["writing", "data writing", "writer", "dictwriter", "serialization"],
            "question": "Explain techniques for serializing structured Python data into CSV format using csv.writer and csv.DictWriter. Discuss delimiter customization, quoting strategies, dialect registration, and newline handling.",
            "model_answer": (
                "Exporting structured Python data into CSV format requires reliable serialization that preserves field boundaries and adheres to RFC 4180 standards. The standard library provides csv.writer for sequence-based data and csv.DictWriter for mapping collections of dictionary records directly into tabular outputs. Writing commences by instantiating the writer object bound to an open text stream configured with newline='' to prevent duplicate carriage returns on Windows environments.\n\nWhen working with csv.DictWriter, developers must specify the fieldnames sequence during initialization and explicitly invoke writer.writeheader() before serializing data rows. Subsequent records are written using writer.writerow(dict_row) or writer.writerows(list_of_dicts). DictWriter verifies that each dictionary contains expected keys, raising a ValueError if extraneous keys appear unless extrasaction='ignore' is configured.\n\nDelimited files frequently encounter embedded special characters, such as commas, quotation marks, or newlines within cell values. The csv module addresses this through configurable quoting modes, including csv.QUOTE_MINIMAL, csv.QUOTE_ALL, and csv.QUOTE_NONNUMERIC. For applications with recurring proprietary formatting constraints, developers can register reusable custom formats using csv.register_dialect(), specifying unique delimiters, quote characters, and escape rules across multiple export routines."
            ),
        },
        {
            "keywords": ["missing", "values", "validation", "dirty", "statistics"],
            "question": "Analyze data validation and error handling strategies for processing dirty or incomplete CSV datasets in Python. Explain how corrupt rows, missing fields, type coercion errors, and summary statistics are handled.",
            "model_answer": (
                "Real-world CSV datasets are rarely pristine, frequently containing missing fields, malformed tokens, inconsistent delimiters, and corrupted records. Building resilient data ingestion pipelines requires defensive validation strategies that intercept and isolate errors before they pollute downstream analytical models or relational databases.\n\nDefensive parsing begins during row iteration by verifying schema conformity. Applications check that row lengths match expected column counts and inspect individual fields for empty string sentinels or null placeholders. Type coercion from string representations to numeric floats or integers must be wrapped within try-except blocks catching ValueError and TypeError, allowing corrupted records to be logged to a dead-letter repository rather than aborting batch ingestion.\n\nOnce sanitized, summary statistics such as counts, arithmetic means, minimums, and maximums can be accumulated incrementally during streaming traversal, maintaining O(1) auxiliary memory consumption even on massive files. While the built-in csv module excels at memory-efficient row-by-row streaming, high-throughput exploratory data analysis frequently transitions to pandas, where vectorized functions automatically handle NaN missingness and perform optimized aggregations."
            ),
        },
    ],
    "inheritance": [
        {
            "keywords": ["hierarchy", "class hierarchy", "oop", "single", "multilevel"],
            "question": "Discuss the principles of class inheritance in Python. Explain single, multilevel, and hierarchical inheritance models with illustrative class designs, and analyze how state and behavior are inherited.",
            "model_answer": (
                "Inheritance is a cornerstone of Object-Oriented Programming (OOP) that enables a derived class (subclass) to inherit attributes and methods from one or more base classes (superclasses). This paradigm facilitates code reuse, establishes conceptual hierarchies, and promotes modular maintainability. In Python, all user-defined classes implicitly inherit from the built-in object class, ensuring universal support for basic protocols such as string representation and attribute access.\n\nSingle inheritance involves a derived class extending a single parent class, establishing a direct parent-child relationship such as an Employee base class specialized into a Manager derived class. Multilevel inheritance extends this concept linearly into an ancestral chain, where a class inherits from another child class, such as SeniorManager inheriting from Manager, which in turn inherits from Employee. In hierarchical inheritance, multiple independent derived classes specialize from a common single base class, such as Manager and Developer both inheriting directly from Employee.\n\nState and behavioral inheritance are coordinated through initialization and method lookup. Derived classes inherit all public and protected attributes of their superclasses. When a method or attribute is invoked on a subclass instance, Python inspects the instance dictionary; if absent, it traverses up the inheritance chain until a definition is located. This structure allows developers to define common core operations once in base classes while allowing specialized extensions in child classes."
            ),
        },
        {
            "keywords": ["overriding", "method overriding", "super", "polymorphism"],
            "question": "Examine method overriding and the operational mechanics of the super() function in Python. Explain how derived classes modify inherited behavior and how super() delegates attribute lookup.",
            "model_answer": (
                "Method overriding occurs when a derived class provides a specialized implementation of a method that is already defined within its superclass. This capability is fundamental to runtime polymorphism, allowing client code to invoke a uniform method signature on diverse object instances while triggering behavior tailored to each concrete subclass type. In Python, method overriding is achieved simply by defining a method in the child class with the exact same name as the base class method.\n\nWhile complete replacement of parent behavior is sometimes appropriate, derived classes frequently need to extend base class functionality rather than overwrite it completely. The built-in super() function provides a dynamic proxy that delegates method calls to the next class in the inheritance chain. In constructor methods, invoking super().__init__(*args, **kwargs) ensures that base class state is properly initialized before the subclass executes its own specialized configuration logic.\n\nCrucially, super() does not simply point to the immediate parent class hardcoded in the source code; rather, it resolves methods dynamically at runtime according to the caller's Method Resolution Order (MRO). This dynamic binding is essential for cooperative multiple inheritance, ensuring that every participating superclass constructor is invoked exactly once without duplicate calls or hardcoded couplings."
            ),
        },
        {
            "keywords": ["multiple", "mro", "diamond", "c3", "abstract", "abc"],
            "question": "Analyze multiple inheritance in Python and the diamond problem. Explain how Python resolves method lookup ambiguity using the C3 Method Resolution Order (MRO), and discuss Abstract Base Classes.",
            "model_answer": (
                "Multiple inheritance is an OOP feature wherein a single derived class can inherit from two or more parent classes simultaneously. While powerful for composing behaviors from modular mixins, multiple inheritance introduces architectural ambiguity, classically illustrated by the diamond problem. In a diamond hierarchy, class D inherits from classes B and C, both of which inherit from a common ancestor class A. If both B and C override a method from A, the runtime must determine whether D resolves the method through B or through C.\n\nPython resolves this ambiguity using the C3 Linearization algorithm to construct a deterministic Method Resolution Order (MRO). The C3 algorithm guarantees two essential properties: local precedence ordering (a class's immediate parents are inspected in the exact order specified in its class definition header) and monotonicity (if class X precedes class Y in any parent's MRO, X must precede Y in all derived MROs). Developers can inspect this linear traversal list at any time via ClassName.__mro__ or ClassName.mro().\n\nTo formalize architectural contracts in complex hierarchies, Python provides the abc module for creating Abstract Base Classes (ABCs). An ABC cannot be instantiated directly and defines one or more virtual methods decorated with @abstractmethod. Derived concrete classes are compelled to implement all abstract methods before Python permits instantiation, providing compile-like interface guarantees in a dynamically typed language."
            ),
        },
    ],
    "pillow": [
        {
            "keywords": ["opening", "image opening", "properties", "format", "mode"],
            "question": "Discuss raster image processing fundamentals using Python's Pillow library. Explain image representation as multidimensional pixel arrays, image header inspection, dimensions, and color mode architectures.",
            "model_answer": (
                "Digital image processing in Python relies heavily on Pillow (PIL Fork), the standard library for loading, inspecting, transforming, and saving raster graphic formats. At the fundamental level, a digital raster image is modeled as a two-dimensional grid of discrete picture elements (pixels). The spatial resolution is defined by its width and height, while the depth and color fidelity are determined by the pixel mode and channel bit-depth.\n\nImage ingestion begins with Image.open(file_path). Pillow employs lazy evaluation when opening images: it reads only the file header necessary to determine dimensions, color format, and metadata, deferring actual raster pixel decompression until operations require image data. Critical inspectable properties include image.size (returning a (width, height) tuple in pixels), image.format (identifying file encodings such as JPEG or PNG), and image.mode (denoting channel layouts such as RGB, RGBA, or L).\n\nUnderstanding color modes is vital for proper graphic pipeline design. The 'RGB' mode represents true-color images across three 8-bit channels for Red, Green, and Blue, with values from 0 to 255. The 'RGBA' mode supplements RGB with an alpha transparency channel, essential for non-rectangular compositing. Grayscale images utilize 'L' mode, representing single-channel luminance. Correctly reading and handling these modes prevents color distortion and channel mismatch errors during processing."
            ),
        },
        {
            "keywords": ["manipulation", "image manipulation", "transformations", "filters", "resize"],
            "question": "Examine image manipulation and spatial filtering techniques in Pillow. Explain how affine transformations, resizing algorithms with resampling filters, and convolution kernels are applied.",
            "model_answer": (
                "Image manipulation in Pillow encompasses spatial geometric transformations and neighborhood pixel filtering, enabling automated graphic workflows and computer vision preprocessing. Geometric operations alter the pixel coordinate mapping without modifying underlying color space definitions. Cropping is performed using image.crop(box), which extracts a rectangular bounding region defined by a four-element tuple of coordinates.\n\nResizing and scaling require careful mathematical interpolation to prevent aliasing and visual degradation. Invoking image.resize((width, height), resample=Image.Resampling.LANCZOS) computes target pixel values using high-quality sinc interpolation, preserving edge sharpness and high-frequency textures when downsampling. Rotation is achieved via image.rotate(angle, expand=True), where the expand flag automatically resizes the canvas bounding box so rotated corners are not clipped.\n\nSpatial filtering applies convolution kernels across the image grid to enhance or suppress specific spatial frequencies. Pillow provides the ImageFilter module, supporting predefined convolution matrices such as ImageFilter.BLUR, ImageFilter.SHARPEN, and ImageFilter.CONTOUR. By applying a blur filter, high-frequency noise is attenuated; conversely, edge-detection and sharpening kernels amplify spatial intensity gradients, highlighting boundaries for subsequent feature extraction."
            ),
        },
        {
            "keywords": ["saving", "image saving", "grayscale", "conversion", "optimization"],
            "question": "Analyze color-space transformations and image serialization in Python with Pillow. Explain the mathematical formulation for converting RGB images to luminance grayscale ('L' mode) and discuss image optimization.",
            "model_answer": (
                "Color-space transformations allow graphic pipelines to adapt image channels to specific analytical tasks or storage constraints. The most prominent transformation is converting a three-channel RGB color image into a single-channel grayscale representation. In Pillow, this is executed by calling image.convert('L'). Rather than taking a simple unweighted arithmetic average of R, G, and B, Pillow applies the ITU-R 601-2 luma transform: 0.299 R + 0.587 G + 0.114 B. This weighted formula accounts for human trichromatic vision, which is significantly more sensitive to green wavelengths than red or blue.\n\nSerialization and file export are handled through image.save(output_path). Pillow infers the target file format from the file extension or through an explicit format argument. When serializing to lossy formats like JPEG, developers can supply a quality parameter from 1 to 95 and enable progressive=True for web streaming. When exporting to lossless formats like PNG, the optimize=True flag triggers additional compression passes to minimize storage footprint without degrading pixel fidelity.\n\nProper resource lifecycle management is essential when handling large volumes of high-resolution images in memory. Pillow images should be opened within a with statement or explicitly closed using image.close() once processing concludes. This guarantees that underlying file descriptors and memory-mapped buffers are released immediately, preventing operating system resource exhaustion during batch processing."
            ),
        },
    ],
    "polymorphism": [
        {
            "keywords": ["operator", "operator overloading", "dunder", "special methods"],
            "question": "Examine operator overloading in Python as a manifestation of polymorphism. Explain how Python maps arithmetic, comparison, and container operators to special dunder methods within custom classes.",
            "model_answer": (
                "Polymorphism in object-oriented programming describes the ability of different types to respond to the same interface or operations in type-appropriate ways. In Python, operator overloading is a direct realization of polymorphism, allowing custom user-defined classes to intercept and redefine how standard language operators behave when applied to instances of those classes.\n\nPython implements operator overloading through its Data Model by mapping symbols (+, -, *, ==, <, []) to special double-underscore methods known as dunder methods. When an expression such as obj1 + obj2 is evaluated, Python internally translates the expression into the method invocation type(obj1).__add__(obj1, obj2). For instance, implementing __add__(self, other) in a custom 2D Vector class allows natural vector addition (v3 = v1 + v2), returning a new Vector instance while validating that the operand types are compatible.\n\nIn addition to binary arithmetic, Python supports rich comparison overloading via __eq__, __lt__, and __le__, container indexing via __getitem__ and __setitem__, and string conversions via __repr__ and __str__. If a left-hand operand does not support the operation with the right-hand type, it returns NotImplemented, prompting Python to try the right-hand operand's reflected method (such as __radd__). This protocol ensures intuitive, expressive, and cohesive code."
            ),
        },
        {
            "keywords": ["method overriding", "polymorphic", "duck typing", "dynamic"],
            "question": "Discuss the concept and application of polymorphism in Python. Explain how dynamic typing and duck typing enable polymorphic method dispatch without requiring rigid class hierarchies.",
            "model_answer": (
                "In classical statically typed languages, polymorphism typically requires explicit subtyping, where classes must implement a common formal interface or inherit from an abstract base class. In Python, polymorphism is fundamentally rooted in dynamic typing and the philosophy of duck typing: if an object walks like a duck and quacks like a duck, it is treated as a duck. Polymorphic behavior does not depend on an object's position in an inheritance tree, but rather on whether it provides the required methods and attributes at runtime.\n\nDuck typing allows client functions to interact with heterogeneous objects uniformly. For example, a function designed to process file streams can accept a real disk file handle, an in-memory io.StringIO buffer, or a custom network socket stream, provided that each object implements the .read() and .write() interface. The consumer function does not perform explicit type checks such as isinstance(); instead, it simply calls the expected method, allowing Python to dispatch dynamically.\n\nThis approach yields high architectural flexibility and code reusability. Systems can introduce new component implementations without modifying existing business logic or rewriting class hierarchies. To safeguard against runtime missing-attribute errors, defensive Python code uses hasattr() checks or follows the EAFP principle (Easier to Ask for Forgiveness than Permission), wrapping operations in try-except AttributeError blocks to handle missing capabilities gracefully."
            ),
        },
        {
            "keywords": ["interface", "abstract", "abc", "contracts", "base class"],
            "question": "Analyze polymorphic interface design in Python using the abc module. Explain how @abstractmethod enforces method implementation contracts across derived classes.",
            "model_answer": (
                "While dynamic duck typing offers exceptional flexibility, large-scale enterprise codebases often require formal interface contracts to ensure structural consistency and prevent incomplete subclass implementations. Python fulfills this need through the abc (Abstract Base Classes) module, which provides the infrastructure for defining formal interfaces without compromising Python's dynamic nature.\n\nAn Abstract Base Class is declared by inheriting from abc.ABC and decorating interface method signatures with the @abstractmethod decorator. Abstract methods contain no operational implementation—or contain only default docstrings and pass statements. Once a class contains at least one abstract method, Python's runtime forbids instantiating that class directly, raising a TypeError if a developer attempts to create an instance.\n\nDerived concrete classes are strictly obligated to provide concrete overrides for every declared abstract method before instantiation is permitted. This compile-like contract ensures that all participating subclasses adhere to the prescribed API, enabling dependable polymorphic dispatch across heterogeneous components. Furthermore, ABCs support virtual subclassing via the register() method, allowing classes that implement the interface independently to be recognized as instances by isinstance() without formal inheritance."
            ),
        },
    ],
    "socket": [
        {
            "keywords": ["connection", "connection setup", "lifecycle", "tcp", "bind", "listen"],
            "question": "Discuss client-server network programming in Python using the socket module. Detail the complete TCP connection lifecycle, explaining socket initialization, interface binding, passive listening, and teardown.",
            "model_answer": (
                "Network programming in Python is anchored by the standard socket module, which provides a direct interface to the operating system's Berkeley sockets API. Sockets serve as bidirectional communication endpoints for exchanging byte streams across local networks or the internet. Applications configure transport behavior by specifying address families (such as AF_INET for IPv4 or AF_INET6 for IPv6) and socket types (such as SOCK_STREAM for connection-oriented TCP or SOCK_DGRAM for connectionless UDP).\n\nThe server-side TCP lifecycle involves four systematic operational stages: initialization, binding, passive listening, and connection acceptance. The server initializes a socket with socket.socket(AF_INET, SOCK_STREAM) and binds it to an IP interface and port using server.bind((host, port)). Invoking server.listen(backlog) places the socket into passive mode, establishing a kernel connection queue. Finally, server.accept() blocks execution until a client initiates a three-way handshake, returning a distinct client communication socket along with the client's network address tuple.\n\nOn the client side, initialization is followed by client.connect((host, port)), which actively initiates the TCP handshake with the listening server. Once established, both endpoints transmit and receive data streams. Communication concludes with clean teardown: invoking close() on the socket flushes pending buffers, terminates the underlying TCP session via FIN-ACK packet exchanges, and releases operating system socket descriptors."
            ),
        },
        {
            "keywords": ["data transmission", "transmission", "framing", "sendall", "recv", "bytes"],
            "question": "Analyze stream-oriented data transmission and application-layer framing in Python socket programming. Explain why TCP is a byte stream, how sendall and recv operate, and how message boundaries are managed.",
            "model_answer": (
                "TCP is fundamentally a connection-oriented, reliable byte-stream protocol, which has profound implications for application developers. Unlike message-oriented protocols, TCP guarantees in-order, error-free byte delivery, but it provides no concept of message boundaries or packet delimiters. Data written across multiple socket write calls may arrive at the receiving end concatenated into a single chunk, or a single large transmission may be fragmented across multiple small read buffers.\n\nData transmission in Python requires explicit byte serialization. Strings must be encoded into raw bytes using .encode('utf-8') prior to transmission and decoded using .decode('utf-8') upon receipt. When transmitting, developers should use socket.sendall(data) rather than socket.send(data), as send() may transmit only a partial subset of the byte buffer under network backpressure, whereas sendall() continues sending in a loop until the entire payload is delivered.\n\nBecause recv(buffer_size) returns whatever bytes are currently available in the kernel buffer up to the buffer limit, robust network applications implement application-layer framing protocols. Common framing techniques include prefixing each message with a fixed-width binary header specifying the payload length (such as a 4-byte big-endian integer), or using distinctive delimiter tokens such as newline characters. The receiving loop accumulates incoming byte fragments into an internal buffer until a complete framed message is recognized, ensuring predictable application parsing."
            ),
        },
        {
            "keywords": ["connection closing", "concurrency", "non-blocking", "multiplexing", "selectors"],
            "question": "Examine concurrent and non-blocking network architectures in Python. Compare multi-threaded socket servers with non-blocking I/O multiplexing using the selectors module for handling concurrent connections.",
            "model_answer": (
                "A basic iterative socket server can only service one client connection at a time, leaving all other incoming clients blocked in the kernel queue until the active session closes. To handle high volumes of concurrent clients, network architectures employ either multi-threaded concurrency or non-blocking I/O multiplexing.\n\nIn a multi-threaded server architecture, the main server loop accepts incoming client connections and immediately spawns a dedicated worker thread (or dispatches the connection to a ThreadPoolExecutor) to manage data exchange with that specific client. While straightforward to conceptualize and implement, the thread-per-client model suffers from high operating system memory overhead and context-switching penalties when scaling to thousands of concurrent connections.\n\nFor scalable, high-throughput network architectures, Python provides the selectors module to implement event-driven I/O multiplexing built on operating system primitives like epoll on Linux or kqueue on BSD/macOS. Server and client sockets are configured into non-blocking mode using socket.setblocking(False) and registered with a DefaultSelector for read or write readiness events. The server executes an event loop calling selector.select(), which sleeps until network activity occurs on any registered socket. This single-threaded, event-driven pattern achieves immense concurrency with minimal memory overhead, forming the architectural foundation of modern frameworks like asyncio."
            ),
        },
    ],
}


def get_descriptive_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, str, None, None]:
    variants = DESCRIPTIVE_REGISTRY.get(domain)
    if variants:
        sub_lower = (subtopic or "").lower()
        matched = None
        for v in variants:
            if any(kw in sub_lower for kw in v.get("keywords", [])):
                matched = v
                break
        if matched is None:
            matched = variants[index % len(variants)]
        return matched["question"], matched["model_answer"], None, None

    # General Fallback using rotating varied question templates (continuous narrative paragraphs, NO numbered points)
    fallback_templates = [
        (
            f"Provide a comprehensive technical exposition of {subtopic} in {topic}. Analyze its architectural role, runtime execution mechanisms, and practical significance within {subject}.",
            (
                f"A comprehensive examination of {subtopic} within {topic} requires analyzing its fundamental architectural design, operational lifecycle, and runtime characteristics in {subject}.\n\n"
                f"At its core, {subtopic} establishes a structured abstraction layer that encapsulates state, coordinates component interactions, and enforces interface boundaries. During runtime execution, incoming inputs and parameters are systematically validated before control flow transitions to operational routines, preventing localized faults from cascading into systemic failures.\n\n"
                f"From a practical perspective within {subject}, adopting {subtopic} ensures deterministic resource management and modular extensibility. High-quality implementations incorporate defensive error handling, adhere to established design patterns, and maintain thread and memory safety across diverse deployment environments."
            ),
        ),
        (
            f"Critically analyze the implementation principles, operational workflows, and error management strategies associated with {subtopic} in {topic}.",
            (
                f"Implementing {subtopic} effectively in {topic} depends on a thorough understanding of its execution pipeline, internal state transformations, and defensive programming considerations.\n\n"
                f"The operational workflow begins with initialization and resource reservation, followed by the systematic processing of data streams and algorithmic routines. Throughout this lifecycle, {subtopic} maintains strict invariants, ensuring that state transitions occur deterministically and that all temporary artifacts remain safely isolated within operational boundaries.\n\n"
                f"Furthermore, resilient software engineering in {subject} demands robust fault mitigation when interacting with {subtopic}. Developers must anticipate edge cases, handle exceptional events gracefully, and guarantee that underlying system handles, buffers, and synchronization locks are released deterministically upon completion."
            ),
        ),
        (
            f"Discuss the design trade-offs, performance implications, and architectural integration of {subtopic} within {topic}.",
            (
                f"Evaluating {subtopic} in the broader architecture of {topic} involves balancing computational efficiency, maintainability, and resource utilization across {subject}.\n\n"
                f"Architecturally, {subtopic} facilitates modular decoupling by standardizing component contracts and abstracting low-level platform dependencies. This separation of concerns simplifies unit testing, facilitates horizontal scalability, and accelerates iterative software maintenance across complex development workflows.\n\n"
                f"Nonetheless, engineering teams must evaluate the runtime overhead introduced by abstraction layers. Factors such as memory consumption, context-switching latency, and I/O serialization bottlenecks should be profiled rigorously to ensure that {subtopic} delivers high throughput while preserving structural integrity and security guarantees."
            ),
        ),
        (
            f"Examine how {subtopic} contributes to modularity, maintainability, and system reliability in {topic}. Discuss practical challenges and best practices in {subject}.",
            (
                f"Modularity and software maintainability are fundamental tenets of engineering in {topic}, and {subtopic} plays a pivotal role in enforcing these qualities.\n\n"
                f"By organizing domain logic into cohesive, well-defined units, {subtopic} reduces tight coupling between disparate subsystems. When modifications or schema evolutions occur, the impact remains localized to specific interfaces, minimizing unintended regression risks throughout {subject}.\n\n"
                f"Adhering to industry best practices requires establishing comprehensive test suites, enforcing strict static typing where applicable, and documenting edge-case behavior. By prioritizing clean abstraction and defensive design, software architects can leverage {subtopic} to build scalable, fault-tolerant, and maintainable systems."
            ),
        ),
    ]
    cycle = index // len(fallback_templates)
    variant_idx = index % len(fallback_templates)
    base_q, base_a = fallback_templates[variant_idx]
    if cycle > 0:
        angle_prefixes = [
            "From the perspective of production reliability and state management, ",
            "Considering scaling constraints and operational boundaries, ",
            "With applied emphasis on defensive engineering and fault containment, ",
            "In the context of modern architecture and system evolution, ",
            "Under enterprise deployment constraints and rigorous verification requirements, ",
            "Evaluating operational trade-offs and performance characteristics, ",
        ]
        prefix = angle_prefixes[(cycle - 1) % len(angle_prefixes)]
        q_text = f"{prefix}{base_q[0].lower()}{base_q[1:]}"
    else:
        q_text = base_q
    return q_text, base_a, None, None


# ==============================================================================
# CODING DATA
# ==============================================================================

CODING_REGISTRY: dict[str, dict[str, Any]] = {
    "exception": {
        "question": "Write a Python program that accepts two numbers from the user, performs division, and handles ZeroDivisionError, ValueError, and unexpected exceptions with appropriate user messages.",
        "answer": '''def safe_divide():
    try:
        num1 = float(input("Enter numerator: "))
        num2 = float(input("Enter denominator: "))
        result = num1 / num2
    except ZeroDivisionError:
        print("Error: Division by zero is undefined.")
    except ValueError:
        print("Error: Invalid numeric input. Please enter numbers only.")
    except Exception as err:
        print(f"An unexpected error occurred: {err}")
    else:
        print(f"Result: {result}")
    finally:
        print("Calculation operation completed.")

# Example invocation:
# safe_divide()''',
        "expected_approach": "Enclose user input conversion and division inside a try block, handle ZeroDivisionError and ValueError specifically, catch generic Exception for unexpected faults, and include else and finally clauses.",
        "constraints": [
            "Must catch ZeroDivisionError when denominator is zero",
            "Must catch ValueError on non-numeric input",
            "Must use finally to confirm operation completion"
        ],
        "examples": [
            "Input: 10, 2 -> Output: Result: 5.0",
            "Input: 10, 0 -> Output: Error: Division by zero is undefined."
        ],
        "explanation": "Demonstrates defensive exception handling: catches specific error types to provide tailored feedback, and uses else/finally to separate result output from cleanup."
    },
    "multithreading": {
        "question": "Write a Python program using the threading module that creates two threads: Thread 1 prints numbers from 1 to 10, and Thread 2 prints the squares of numbers from 1 to 10 concurrently.",
        "answer": '''import threading
import time

def print_numbers():
    for i in range(1, 11):
        print(f"Thread 1 (Number): {i}")
        time.sleep(0.02)

def print_squares():
    for i in range(1, 11):
        print(f"Thread 2 (Square): {i * i}")
        time.sleep(0.02)

# Create two threads
t1 = threading.Thread(target=print_numbers, name="NumberThread")
t2 = threading.Thread(target=print_squares, name="SquareThread")

# Start both threads
t1.start()
t2.start()

# Wait for both threads to finish
t1.join()
t2.join()
print("Both threads finished execution.")''',
        "expected_approach": "Define two worker functions, instantiate two threading.Thread objects passing target functions, start them concurrently via start(), and synchronize completion using join().",
        "constraints": [
            "Must instantiate threads using threading.Thread",
            "Must invoke .start() on both threads before calling .join()",
            "Must print numbers and squares from 1 to 10"
        ],
        "examples": [
            "Thread 1 (Number): 1; Thread 2 (Square): 1; Thread 1 (Number): 2; ... Both threads finished execution."
        ],
        "explanation": "Demonstrates concurrent execution: Thread 1 and Thread 2 run interleaved by the OS and Python scheduler, and join() guarantees completion before the main program finishes."
    },
    "turtle": {
        "question": "Write a Python program using the turtle module to draw a square and an equilateral triangle with different fill colors.",
        "answer": '''import turtle

s = turtle.Screen()
s.title("Geometric Shapes")
t = turtle.Turtle()
t.speed(3)

# 1. Draw a red square
t.pencolor("red")
t.fillcolor("salmon")
t.begin_fill()
for _ in range(4):
    t.forward(80)
    t.right(90)
t.end_fill()

# Reposition pen
t.penup()
t.forward(120)
t.pendown()

# 2. Draw a blue triangle
t.pencolor("blue")
t.fillcolor("lightblue")
t.begin_fill()
for _ in range(3):
    t.forward(80)
    t.left(120)
t.end_fill()

t.hideturtle()
turtle.done()''',
        "expected_approach": "Create turtle screen and cursor, loop four times with 90-degree turns for the square, reposition using penup/pendown, and loop three times with 120-degree turns for the triangle, applying begin_fill/end_fill.",
        "constraints": [
            "Square must use four 90-degree turns",
            "Triangle must use three 120-degree turns",
            "Must apply begin_fill() and end_fill() for color filling"
        ],
        "examples": [
            "Draws a filled square followed by a filled triangle separated by a 120-pixel gap."
        ],
        "explanation": "Combines turtle movement commands with pen controls and fill functions to draw clean geometric figures on a Cartesian canvas."
    },
    "pillow": {
        "question": "Write a Python program using the Pillow (PIL) library to open an image, display its dimensions, resize it to 300x300 pixels, rotate it by 90 degrees, convert it to grayscale, and save it.",
        "answer": '''from PIL import Image

def process_image(input_path: str, output_path: str):
    # Open image
    with Image.open(input_path) as img:
        # Display dimensions and format
        width, height = img.size
        print(f"Original Dimensions: {width} x {height}, Format: {img.format}")

        # Resize to 300x300
        resized = img.resize((300, 300))

        # Rotate by 90 degrees
        rotated = resized.rotate(90, expand=True)

        # Convert to grayscale ('L' mode)
        grayscale = rotated.convert("L")

        # Save processed image
        grayscale.save(output_path)
        print(f"Saved processed image to {output_path}")''',
        "expected_approach": "Use Image.open() with a context manager, inspect img.size, apply resize((300, 300)), rotate(90), convert('L'), and write to disk with save().",
        "constraints": [
            "Resize dimensions must be exactly (300, 300)",
            "Grayscale conversion must use 'L' mode",
            "Must save the resulting image"
        ],
        "examples": [
            "Input: 'sample.jpg' (800x600) -> Output: 'output.jpg' (300x300 grayscale rotated 90 deg)"
        ],
        "explanation": "Illustrates standard Pillow pipeline: loading, dimension inspection, geometric transformations (resize/rotate), color space conversion (RGB to grayscale), and disk serialization."
    },
    "csv": {
        "question": "Write a Python program to read a student CSV dataset using csv.DictReader, identify missing score values, and calculate the average score of valid entries.",
        "answer": '''import csv

def analyze_student_scores(csv_filepath: str):
    with open(csv_filepath, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        total_score = 0.0
        valid_count = 0
        missing_count = 0

        for row in reader:
            score_raw = row.get("Final_Score", "").strip()
            if not score_raw:
                missing_count += 1
                continue
            try:
                score = float(score_raw)
                total_score += score
                valid_count += 1
            except ValueError:
                missing_count += 1

        avg_score = (total_score / valid_count) if valid_count > 0 else 0.0
        print(f"Valid Records: {valid_count}")
        print(f"Missing/Invalid Scores: {missing_count}")
        print(f"Average Final Score: {avg_score:.2f}")
        return avg_score''',
        "expected_approach": "Open CSV file with encoding='utf-8', iterate with csv.DictReader, validate numeric string, accumulate scores, handle ValueError, and compute arithmetic mean.",
        "constraints": [
            "Must use csv.DictReader",
            "Must defensively handle missing or non-numeric entries",
            "Must compute average over valid records"
        ],
        "examples": [
            "Input: CSV with scores [80, 90, '', 70] -> Output: Valid: 3, Missing: 1, Average: 80.00"
        ],
        "explanation": "Demonstrates robust CSV data ingestion: DictReader allows header-based column access, while defensive validation isolates missing and corrupted values before computing statistics."
    },
    "inheritance": {
        "question": "Create a base class Employee with name and salary attributes, and derived classes Manager and Developer with specialized attributes and display methods using super().",
        "answer": '''class Employee:
    def __init__(self, name: str, salary: float):
        self.name = name
        self.salary = salary

    def display(self):
        print(f"Employee: {self.name}, Salary: ${self.salary:,.2f}")

class Manager(Employee):
    def __init__(self, name: str, salary: float, department: str):
        super().__init__(name, salary)
        self.department = department

    def display(self):
        super().display()
        print(f"Role: Manager, Department: {self.department}")

class Developer(Employee):
    def __init__(self, name: str, salary: float, language: str):
        super().__init__(name, salary)
        self.language = language

    def display(self):
        super().display()
        print(f"Role: Developer, Language: {self.language}")

# Example usage:
# m = Manager("Alice", 95000, "Engineering")
# m.display()''',
        "expected_approach": "Define Employee with __init__ and display, inherit Employee in Manager and Developer, call super().__init__ to initialize common attributes, and override display() with super().display().",
        "constraints": [
            "Manager and Developer must inherit from Employee",
            "Must use super().__init__ in child constructors",
            "Must override display() in child classes"
        ],
        "examples": [
            "m = Manager('Alice', 95000, 'Engineering'); m.display() -> Prints employee name, salary, role, and department."
        ],
        "explanation": "Demonstrates object-oriented inheritance and method overriding in Python: subclasses reuse parent logic via super() and extend state with role-specific attributes."
    },
    "polymorphism": {
        "question": "Create a Python class ComplexNumber with real and imaginary parts, and overload the addition (+) operator using the __add__() dunder method.",
        "answer": '''class ComplexNumber:
    def __init__(self, real: float, imag: float):
        self.real = float(real)
        self.imag = float(imag)

    def __add__(self, other: "ComplexNumber") -> "ComplexNumber":
        if isinstance(other, ComplexNumber):
            return ComplexNumber(self.real + other.real, self.imag + other.imag)
        return NotImplemented

    def __str__(self) -> str:
        sign = "+" if self.imag >= 0 else "-"
        return f"{self.real} {sign} {abs(self.imag)}i"

# Usage demonstration:
c1 = ComplexNumber(3, 4)
c2 = ComplexNumber(1, -2)
c3 = c1 + c2  # Automatically calls c1.__add__(c2)
print(f"c1 + c2 = {c3}")  # Output: 4.0 + 2.0i''',
        "expected_approach": "Define ComplexNumber with real and imag attributes, implement __add__ to return a new ComplexNumber with summed components, and implement __str__ for formatted printing.",
        "constraints": [
            "Must implement __add__(self, other)",
            "Must return a new ComplexNumber instance",
            "Must handle type validation with NotImplemented fallback"
        ],
        "examples": [
            "ComplexNumber(3, 4) + ComplexNumber(1, 2) -> ComplexNumber(4, 6)"
        ],
        "explanation": "Demonstrates operator overloading: Python's data model translates the binary '+' operator into a call to __add__, allowing custom mathematical types to behave idiomatically."
    },
    "socket": {
        "question": "Write basic Python TCP client and server scripts using the socket module where the client sends a roll number and the server returns a student result.",
        "answer": '''import socket

# Server implementation:
def run_server(host="127.0.0.1", port=65432):
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((host, port))
    server.listen(1)
    print(f"Server listening on {host}:{port}...")

    conn, addr = server.accept()
    with conn:
        print(f"Connected by {addr}")
        roll_no = conn.recv(1024).decode("utf-8").strip()
        result = f"Student {roll_no}: Passed with Grade A"
        conn.sendall(result.encode("utf-8"))
    server.close()

# Client implementation:
def run_client(roll_no="101", host="127.0.0.1", port=65432):
    client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client.connect((host, port))
    client.sendall(roll_no.encode("utf-8"))
    response = client.recv(1024).decode("utf-8")
    print(f"Server response: {response}")
    client.close()''',
        "expected_approach": "Create TCP sockets using AF_INET and SOCK_STREAM, set up server with bind, listen, and accept, connect client with connect, and exchange UTF-8 encoded bytes using sendall and recv.",
        "constraints": [
            "Must use socket.socket(socket.AF_INET, socket.SOCK_STREAM)",
            "Server must call bind, listen, and accept",
            "Must encode strings to bytes before sending"
        ],
        "examples": [
            "Client sends '101' -> Server receives '101' and replies 'Student 101: Passed with Grade A'"
        ],
        "explanation": "Demonstrates end-to-end TCP client-server communication using Python's standard socket library: connection handshake, byte encoding/decoding, and clean socket teardown."
    }
}


def get_coding_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, str, str, list[str], list[str], str]:
    entry = CODING_REGISTRY.get(domain)
    if entry and (index // 8) == 0:
        return entry["question"], entry["answer"], entry["expected_approach"], entry["constraints"], entry["examples"], entry["explanation"]

    # Specialized cycle or fallback questions tailored by subtopic
    fn_name = re.sub(r'[^a-zA-Z0-9]+', '_', subtopic.strip().lower()).strip('_') or 'operation'
    q_text = f"Write a Python function or module implementing defensive data validation and error handling for {subtopic} within {topic}."
    answer = f'''def execute_{fn_name}_workflow(records: list[dict], threshold: float = 0.0) -> dict:
    """
    Execute defensive data validation for {subtopic} in {topic}.
    """
    if not isinstance(records, list):
        raise TypeError("records must be provided as a list of dictionaries")

    successful_entries = []
    skipped_count = 0

    for item in records:
        if not isinstance(item, dict):
            skipped_count += 1
            continue
        raw_val = item.get("metric", 0.0)
        try:
            val = float(raw_val)
            if val >= threshold:
                successful_entries.append({{"id": item.get("id", "unknown"), "metric": val}})
        except (ValueError, TypeError):
            skipped_count += 1

    return {{
        "total_evaluated": len(records),
        "valid_count": len(successful_entries),
        "skipped_count": skipped_count,
        "records": successful_entries
    }}'''
    approach = f"Iterate through records, defensively validate dictionary types, cast metric values with error handling, and return a clean summary dictionary for {subtopic}."
    constraints = [
        "Time complexity: O(n) where n is input record length",
        "Must defensively catch TypeError and ValueError during parsing"
    ]
    examples = [
        f'execute_{fn_name}_workflow([{{ "id": "T1", "metric": 42.5 }}], threshold=10.0) -> {{ "total_evaluated": 1, "valid_count": 1, "skipped_count": 0, "records": [...] }}'
    ]
    explanation = f"Provides a reliable, self-contained processing routine for {subtopic} in {topic} with graceful error containment and structured feedback."
    return q_text, answer, approach, constraints, examples, explanation


# ==============================================================================
# NUMERICAL DATA
# ==============================================================================

NUMERICAL_REGISTRY: dict[str, dict[str, Any]] = {
    "multithreading": {
        "question": "A sequential workload in Python takes 120 seconds to process a batch. When parallelized across 4 worker threads, 25% of the execution time is strictly sequential (Amdahl's Law). Calculate the theoretical parallel execution time and the resulting speedup factor.",
        "problem_statement": "Sequential execution time T_serial = 120s. Number of threads N = 4. Serial fraction s = 0.25, parallel fraction p = 0.75. Calculate the parallel execution time T_parallel and speedup S.",
        "final_answer": "52.5 seconds (2.29x speedup)",
        "solution_steps": [
            "Step 1: Calculate sequential component time: T_serial_part = 120 * 0.25 = 30.0 seconds.",
            "Step 2: Calculate parallelized component time: T_parallel_part = (120 * 0.75) / 4 = 90.0 / 4 = 22.5 seconds.",
            "Step 3: Total parallel execution time T_parallel = 30.0 + 22.5 = 52.5 seconds.",
            "Step 4: Speedup factor S = 120 / 52.5 = 2.286x (rounded to 2.29x)."
        ],
        "units": "seconds / speedup factor",
        "explanation": "Applies Amdahl's Law to concurrent task distribution: non-parallelizable sequential bottlenecks limit maximum achievable speedup regardless of thread count."
    },
    "pillow": {
        "question": "Calculate the uncompressed raw memory size in megabytes (MB) required to store a 24-bit RGB color image with a resolution of 1920 x 1080 pixels (assuming 1 MB = 1,024 x 1,024 bytes).",
        "problem_statement": "Resolution = 1920 x 1080 pixels. Color model = 24-bit RGB (3 bytes per pixel: Red, Green, Blue). Calculate total uncompressed size in bytes and convert to megabytes.",
        "final_answer": "5.93 MB",
        "solution_steps": [
            "Step 1: Total pixel count = 1920 * 1080 = 2,073,600 pixels.",
            "Step 2: Total bytes = 2,073,600 pixels * 3 bytes/pixel = 6,220,800 bytes.",
            "Step 3: Convert to MB = 6,220,800 / (1024 * 1024) = 5.9326 MB, rounded to 5.93 MB."
        ],
        "units": "MB",
        "explanation": "Calculates bitmap heap allocation for uncompressed raster images in Pillow. An uncompressed 1080p RGB frame requires approximately 5.93 MB of memory."
    },
    "socket": {
        "question": "A client transmits a 50 megabyte (MB) dataset to a server across a network connection with an effective throughput of 8 megabits per second (Mbps). Calculate the transmission time in seconds (assume 1 byte = 8 bits).",
        "problem_statement": "Data size = 50 MB. Bandwidth = 8 Mbps. 1 MB = 8 Megabits (Mb). Calculate transmission time T.",
        "final_answer": "50.0 seconds",
        "solution_steps": [
            "Step 1: Convert data size from Megabytes to Megabits: 50 MB * 8 = 400 Megabits (Mb).",
            "Step 2: Calculate transmission time T = Total Megabits / Bandwidth = 400 Mb / 8 Mbps = 50.0 seconds."
        ],
        "units": "seconds",
        "explanation": "Computes network transmission delay for socket streams, determining buffer transfer latency under bandwidth constraints."
    },
    "csv": {
        "question": "A dataset contains 500 records. If 35 records have missing values in Attendance, 25 in Final_Score, and 10 records have missing values in both fields, calculate the percentage of complete records with zero missing values.",
        "problem_statement": "Total records = 500. Missing Attendance = 35. Missing Score = 25. Missing both = 10. Calculate complete records percentage.",
        "final_answer": "450 complete records (90.0%)",
        "solution_steps": [
            "Step 1: Use inclusion-exclusion: Total records with at least one missing value = 35 + 25 - 10 = 50 records.",
            "Step 2: Number of complete records = 500 - 50 = 450 records.",
            "Step 3: Percentage of complete records = (450 / 500) * 100 = 90.0%."
        ],
        "units": "records / %",
        "explanation": "Calculates data completeness metrics in exploratory data analysis (EDA) using the principle of inclusion-exclusion."
    }
}


def get_numerical_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, str, str, list[str], str, str]:
    entry = NUMERICAL_REGISTRY.get(domain)
    if entry:
        return entry["question"], entry["problem_statement"], entry["final_answer"], entry["solution_steps"], entry["units"], entry["explanation"]

    # General Fallback
    q_text = f"A system executing {subtopic} in {topic} processes 1,200 operations per minute with an average latency of 35 ms. Calculate total active processing time per minute and utilization percentage."
    statement = f"Operations = 1,200 ops/min. Latency = 35 ms = 0.035 s. Calculate active processing time and component utilization."
    final_ans = "42.0 seconds (70.0% utilization)"
    steps = [
        "Step 1: Total active processing time = 1,200 * 0.035 s = 42.0 seconds.",
        "Step 2: Utilization = (42.0 s / 60.0 s) * 100 = 70.0%."
    ]
    units = "seconds / %"
    expl = f"Evaluates operational capacity for {subtopic} in {topic}, showing sustainable 70.0% utilization."
    return q_text, statement, final_ans, steps, units, expl


# ==============================================================================
# SCENARIO BASED DATA
# ==============================================================================

SCENARIO_REGISTRY: dict[str, dict[str, Any]] = {
    "exception": {
        "question": "A production payment processing API crashes unexpectedly whenever a third-party gateway responds with a connection timeout or malformed JSON payload. How should the engineering team redesign the exception handling architecture to ensure high reliability?",
        "expected_approach": "Implement specific exception handling for network and decoding errors, add exponential backoff retry mechanisms, integrate circuit breaker patterns, and provide graceful fallback responses.",
        "answer": (
            "To resolve the production payment gateway crashes:\n"
            "1. Granular Exception Handling: Replace broad or missing try-except blocks with dedicated handlers for requests.exceptions.Timeout, ConnectionError, and json.JSONDecodeError.\n"
            "2. Retry with Exponential Backoff: Wrap transient network faults in an automated retry policy (e.g. 3 attempts with delays of 1s, 2s, 4s) before declaring failure.\n"
            "3. Circuit Breaker Pattern: If gateway error rates exceed 20% over 1 minute, trip the circuit breaker to fail fast and prevent hanging consumer threads.\n"
            "4. Graceful Fallback & Observability: Return a clean 'payment_pending' status to the client, log sanitized diagnostic errors, and publish telemetry metrics to monitoring dashboards."
        ),
        "explanation": "Assesses resilient systems engineering: isolates transient network faults, prevents thread starvation via timeouts, and implements structured fallback strategies."
    },
    "multithreading": {
        "question": "A multithreaded web scraper processing hundreds of URLs occasionally produces corrupted database entries and deadlocks under heavy load. How should the concurrency architecture be redesigned to eliminate race conditions and deadlocks?",
        "expected_approach": "Enforce strict lock acquisition hierarchies, minimize critical section scope, use thread-safe queues (queue.Queue) for producer-consumer decoupling, and configure lock timeouts.",
        "answer": (
            "To resolve the concurrency corruption and deadlocks:\n"
            "1. Producer-Consumer Architecture: Decouple URL fetching from database persistence using a synchronized queue.Queue. Worker threads fetch data and enqueue results; dedicated writer threads commit batches.\n"
            "2. Critical Section Minimization: Move heavy I/O and data formatting outside locked blocks so that mutex locks are held only for brief state updates.\n"
            "3. Deadlock Prevention: Establish a strict, global lock acquisition hierarchy (always acquire Lock A before Lock B) and use lock.acquire(timeout=5.0) to prevent indefinite blocking.\n"
            "4. Thread Pool Management: Replace unbounded thread creation with concurrent.futures.ThreadPoolExecutor with a fixed worker pool size matched to available system resources."
        ),
        "explanation": "Evaluates real-world concurrency engineering: adopting producer-consumer queues, eliminating race conditions through granular locks, and preventing deadlocks with timeouts and ordering."
    },
    "pillow": {
        "question": "A cloud service processes bulk uploads of thousands of user images. Some images are corrupted, others use unsupported formats, and memory usage spikes dangerously. How should the image processing pipeline be designed using Pillow to maintain robustness?",
        "expected_approach": "Validate image formats, detect corrupt files inside try-except blocks with Image.verify(), enforce max image dimension limits (Image.MAX_IMAGE_PIXELS), and stream files using context managers.",
        "answer": (
            "To build a resilient bulk image processing service:\n"
            "1. Integrity Verification: Use Image.open() inside a try-except block and call img.verify() to detect corrupted headers before allocating decompression memory.\n"
            "2. Format Whitelisting: Inspect img.format and reject unsupported extensions before processing.\n"
            "3. Decompression Bomb Protection: Configure Image.MAX_IMAGE_PIXELS to prevent malicious high-resolution images from exhausting RAM.\n"
            "4. Deterministic Resource Management: Use 'with Image.open(...) as img:' to ensure image file handles and temporary buffers are released immediately after processing."
        ),
        "explanation": "Demonstrates defensive image pipeline design: validating formats, detecting corrupt bytes safely, and managing memory allocation to prevent denial-of-service."
    },
    "csv": {
        "question": "An analytics team receives daily CSV dumps with fluctuating column orders, unexpected missing values, and corrupted rows. How should an automated ingestion pipeline in Python be structured to ensure data integrity?",
        "expected_approach": "Use csv.DictReader for header-based column mapping, define schema validation rules, log corrupted rows to an error quarantine file, and generate data quality audit reports.",
        "answer": (
            "To build a reliable automated CSV ingestion pipeline:\n"
            "1. Header-Based Mapping: Use csv.DictReader instead of index-based parsing so that fluctuating column orders do not misalign data fields.\n"
            "2. Schema & Type Validation: Define mandatory field requirements and validate data types defensively using try-except blocks for each row.\n"
            "3. Quarantine Mechanism: Route rows with missing mandatory fields or invalid types into a separate 'quarantined_records.csv' for review, without aborting the entire batch.\n"
            "4. Audit Logging: Generate an ingestion summary reporting total records processed, valid rows committed, and error counts categorized by column."
        ),
        "explanation": "Tests real-world data engineering: schema validation, defensive column mapping, error quarantine, and audit telemetry."
    }
}


def get_scenario_data(
    domain: str,
    topic: str,
    subtopic: str,
    subject: str,
    index: int,
    source_excerpt: str | None = None,
) -> tuple[str, str, str, str]:
    entry = SCENARIO_REGISTRY.get(domain)
    if entry:
        return entry["question"], entry["expected_approach"], entry["answer"], entry["explanation"]

    # General Fallback
    q_text = f"In a production system encountering high failure rates and latency with {subtopic} in {topic}, how should the engineering team diagnose and resolve the issue?"
    approach = f"Profile resource metrics, analyze logs for {subtopic} bottlenecks, implement connection pooling and circuit breaking, and establish automated rollback."
    answer = (
        f"To resolve operational issues with {subtopic} in {topic}:\n"
        f"1. Observability: Review APM traces and logs to identify whether delays stem from CPU contention, I/O bottlenecks, or external service dependencies.\n"
        f"2. Resource Pooling: Replace ad-hoc allocations with pooled resources to prevent exhaustion.\n"
        f"3. Timeout & Circuit Breaking: Enforce request timeouts around {subtopic} operations to prevent cascading thread starvation.\n"
        f"4. Asynchronous Offloading: Decouple non-critical operations using an asynchronous queue to maintain low user latency."
    )
    explanation = f"Evaluates applied systems engineering in {subject}: moving systematically from observability to bottleneck resolution and defensive decoupling."
    return q_text, approach, answer, explanation
