	.build_version macos, 27, 2	sdk_version 27, 2
	.section	__TEXT,__text,regular,pure_instructions
	.globl	_original                       ; -- Begin function original
	.p2align	2
_original:                              ; @original
	.cfi_startproc
; %bb.0:
	cbz	x2, LBB0_7
; %bb.1:
	cmp	x2, #3
	b.ls	LBB0_4
; %bb.2:
	add	x8, x1, #4
	cmp	x0, x8
	b.hs	LBB0_8
; %bb.3:
	add	x8, x0, x2, lsl #2
	cmp	x1, x8
	b.hs	LBB0_8
LBB0_4:
	mov	x8, #0                          ; =0x0
LBB0_5:
	sub	x9, x2, x8
	add	x8, x0, x8, lsl #2
LBB0_6:                                 ; =>This Inner Loop Header: Depth=1
	ldr	w10, [x8]
	ldr	w11, [x1]
	add	w10, w11, w10
	str	w10, [x8], #4
	subs	x9, x9, #1
	b.ne	LBB0_6
LBB0_7:
	ret
LBB0_8:
	cmp	x2, #16
	b.hs	LBB0_10
; %bb.9:
	mov	x8, #0                          ; =0x0
	b	LBB0_14
LBB0_10:
	and	x8, x2, #0xfffffffffffffff0
	ld1r.4s	{ v0 }, [x1]
	add	x9, x0, #32
	mov	x10, x8
LBB0_11:                                ; =>This Inner Loop Header: Depth=1
	ldp	q1, q2, [x9, #-32]
	ldp	q3, q4, [x9]
	add.4s	v1, v0, v1
	add.4s	v2, v0, v2
	add.4s	v3, v0, v3
	add.4s	v4, v0, v4
	stp	q1, q2, [x9, #-32]
	stp	q3, q4, [x9], #64
	subs	x10, x10, #16
	b.ne	LBB0_11
; %bb.12:
	cmp	x2, x8
	b.eq	LBB0_7
; %bb.13:
	tst	x2, #0xc
	b.eq	LBB0_5
LBB0_14:
	mov	x10, x8
	and	x8, x2, #0xfffffffffffffffc
	ld1r.4s	{ v0 }, [x1]
	sub	x9, x10, x8
	add	x10, x0, x10, lsl #2
LBB0_15:                                ; =>This Inner Loop Header: Depth=1
	ldr	q1, [x10]
	add.4s	v1, v0, v1
	str	q1, [x10], #16
	adds	x9, x9, #4
	b.ne	LBB0_15
; %bb.16:
	cmp	x2, x8
	b.ne	LBB0_5
	b	LBB0_7
	.cfi_endproc
                                        ; -- End function
	.globl	_candidate                      ; -- Begin function candidate
	.p2align	2
_candidate:                             ; @candidate
	.cfi_startproc
; %bb.0:
	cbz	x2, LBB1_14
; %bb.1:
	ldr	w8, [x1]
	cmp	x2, #4
	b.hs	LBB1_3
; %bb.2:
	mov	x9, #0                          ; =0x0
	b	LBB1_12
LBB1_3:
	dup.4s	v0, w8
	cmp	x2, #16
	b.hs	LBB1_5
; %bb.4:
	mov	x9, #0                          ; =0x0
	b	LBB1_9
LBB1_5:
	and	x9, x2, #0xfffffffffffffff0
	add	x10, x0, #32
	mov	x11, x9
LBB1_6:                                 ; =>This Inner Loop Header: Depth=1
	ldp	q1, q2, [x10, #-32]
	ldp	q3, q4, [x10]
	add.4s	v1, v1, v0
	add.4s	v2, v2, v0
	add.4s	v3, v3, v0
	add.4s	v4, v4, v0
	stp	q1, q2, [x10, #-32]
	stp	q3, q4, [x10], #64
	subs	x11, x11, #16
	b.ne	LBB1_6
; %bb.7:
	cmp	x2, x9
	b.eq	LBB1_14
; %bb.8:
	tst	x2, #0xc
	b.eq	LBB1_12
LBB1_9:
	mov	x11, x9
	and	x9, x2, #0xfffffffffffffffc
	sub	x10, x11, x9
	add	x11, x0, x11, lsl #2
LBB1_10:                                ; =>This Inner Loop Header: Depth=1
	ldr	q1, [x11]
	add.4s	v1, v1, v0
	str	q1, [x11], #16
	adds	x10, x10, #4
	b.ne	LBB1_10
; %bb.11:
	cmp	x2, x9
	b.eq	LBB1_14
LBB1_12:
	sub	x10, x2, x9
	add	x9, x0, x9, lsl #2
LBB1_13:                                ; =>This Inner Loop Header: Depth=1
	ldr	w11, [x9]
	add	w11, w11, w8
	str	w11, [x9], #4
	subs	x10, x10, #1
	b.ne	LBB1_13
LBB1_14:
	ret
	.cfi_endproc
                                        ; -- End function
.subsections_via_symbols
