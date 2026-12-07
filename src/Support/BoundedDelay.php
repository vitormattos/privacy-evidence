<?php

// SPDX-FileCopyrightText: 2026 Vitor Mattos
// SPDX-License-Identifier: AGPL-3.0-or-later

declare(strict_types=1);

namespace PrivacyEvidence\Support;

/** Bound each polling sleep; database-backed host delay remains authoritative. */
final class BoundedDelay
{
    /**
     * Timeouts cannot be used to suspend workers indefinitely. Sleep is a
     * polling interval, not the minimum host interval enforced by the queue.
     *
     * @psalm-taint-escape sleep
     */
    public static function microseconds(int $requestedMs, int $minMs): int
    {
        if ($minMs < 1 || $minMs > 1000) {
            throw new \InvalidArgumentException('Invalid minimum polling delay.');
        }

        return min(1000, max($requestedMs, $minMs)) * 1000;
    }
}
