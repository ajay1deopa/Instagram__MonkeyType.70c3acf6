# Copyright (c) 2017-present, Facebook, Inc.
# All rights reserved.
#
# This source code is licensed under the BSD-style license found in the
# LICENSE file in the root directory of this source tree.
import importlib
import inspect
import re
import types
from typing import Any, Callable, Optional

from monkeytype.compat import cached_property
from monkeytype.exceptions import InvalidTypeError, NameLookupError


def get_func_fqname(func: Callable[..., Any]) -> str:
    """Return the fully qualified function name."""
    return func.__module__ + "." + func.__qualname__


def get_func_in_module(module: str, qualname: str) -> Callable[..., Any]:
    """Return the function specified by qualname in module.

    Raises:
        NameLookupError if we can't find the named function
        InvalidTypeError if we the name isn't a function
    """
    try:
        # Retrieve the object using the helper function
        obj = get_name_in_module(module, qualname)
    except NameLookupError:
        # Re-raise the exception if the object cannot be found
        raise NameLookupError(f"Cannot find function '{qualname}' in module '{module}'")
    
    # Check if the retrieved object is a function
    if not inspect.isfunction(obj):
        raise InvalidTypeError(f"'{qualname}' in module '{module}' is not a function")
    
    return obj


def get_name_in_module(
    module: str,
    qualname: str,
    attr_getter: Optional[Callable[[Any, str], Any]] = None,
) -> Any:
    """Return the python object specified by qualname in module.

    Raises:
        NameLookupError if the module/qualname cannot be retrieved.
    """
    if attr_getter is None:
        attr_getter = getattr
    try:
        obj = importlib.import_module(module)
    except ModuleNotFoundError:
        raise NameLookupError("No module named '%s'" % (module,))
    walked = []
    for part in qualname.split("."):
        walked.append(part)
        try:
            obj = attr_getter(obj, part)
        except AttributeError:
            raise NameLookupError(
                "Module '%s' has no attribute '%s'" % (module, ".".join(walked))
            )
    return obj


def pascal_case(s: str) -> str:
    return "".join(
        a[0].upper() + a[1:] for a in re.split("([^a-zA-Z0-9])", s) if a.isalnum()
    )
