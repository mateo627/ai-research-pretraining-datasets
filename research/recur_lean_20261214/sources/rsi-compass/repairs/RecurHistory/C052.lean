/-
Copyright (c) 2016 Jeremy Avigad. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Jeremy Avigad
-/
-- RECUR · adaptation to Lean 4.36.0. Reduce scalar multiplication of integers to their product.
import Mathlib.Algebra.Group.Int.Defs

theorem zsmul_int_int (a b : ℤ) : a • b = a * b := rfl

theorem zsmul_int_one (n : ℤ) : n • (1 : ℤ) = n := mul_one _
