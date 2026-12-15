using System.Globalization;

namespace WebClient.Shared.Features.Forecasts;

public static class ForecastData
{
    public const int MaxCount = 69420;
    public static readonly int[] Sizes = [100, 1000, 10000, MaxCount];
    private static readonly string[] Summaries = ["Freezing", "Bracing", "Chilly", "Cool", "Mild", "Warm", "Balmy", "Hot", "Sweltering", "Scorching"];

    public static List<WeatherForecast> Generate(int count, int seed = 42)
    {
        ArgumentOutOfRangeException.ThrowIfNegative(count);
        ArgumentOutOfRangeException.ThrowIfGreaterThan(count, MaxCount);
        var random = new Random(seed);
        var start = new DateTime(2026, 1, 1);
        var result = new List<WeatherForecast>(count);
        Span<byte> bytes = stackalloc byte[16];
        for (var i = 0; i < count; i++)
        {
            random.NextBytes(bytes);
            result.Add(new WeatherForecast(new Guid(bytes), start.AddDays(i), random.Next(-20, 55), Summaries[random.Next(Summaries.Length)]));
        }
        return result;
    }

    internal readonly record struct ForecastSearchFilter(
        string Term,
        CultureInfo Culture,
        bool IsEmpty,
        bool CanMatchGuid,
        bool CanMatchIsoDate,
        bool CanMatchShortDate,
        bool CanMatchTemp);

    internal static ForecastSearchFilter PrepareSearch(string? search, CultureInfo? culture = null)
    {
        if (string.IsNullOrWhiteSpace(search))
            return new ForecastSearchFilter("", culture ?? CultureInfo.InvariantCulture, true, false, false, false, false);

        culture ??= CultureInfo.CurrentCulture;
        var canMatchGuid = search.Length <= 36;
        var canMatchIsoDate = search.Length <= 10;
        var canMatchShortDate = true;
        var nativeZero = culture.NumberFormat.NativeDigits[0] == "0";
        var canMatchTemp = nativeZero;

        var shortPattern = culture.DateTimeFormat.ShortDatePattern;
        var numericShortDate = nativeZero
            && !shortPattern.Contains("MMM", StringComparison.Ordinal)
            && !shortPattern.Contains("ddd", StringComparison.Ordinal)
            && !shortPattern.Contains('g')
            && !shortPattern.Contains('t')
            && !shortPattern.Contains('\'')
            && !shortPattern.Contains('"');
        var dateSeparator = culture.DateTimeFormat.DateSeparator;
        var negativeSign = culture.NumberFormat.NegativeSign;

        foreach (var ch in search)
        {
            var isDigit = (uint)(ch - '0') <= 9;
            var isHex = isDigit || (uint)(ch - 'a') <= 5 || (uint)(ch - 'A') <= 5;
            if (canMatchGuid && !isHex && ch != '-') canMatchGuid = false;
            if (canMatchIsoDate && !isDigit && ch != '-') canMatchIsoDate = false;
            if (numericShortDate && canMatchShortDate && !isDigit && !dateSeparator.Contains(ch)
                && !(ch is '/' or '-' or '.' or ' ' && shortPattern.Contains(ch)))
                canMatchShortDate = false;
            if (canMatchTemp && !isDigit && !negativeSign.Contains(ch)) canMatchTemp = false;
        }

        return new ForecastSearchFilter(search, culture, false, canMatchGuid, canMatchIsoDate, canMatchShortDate, canMatchTemp);
    }

    /// <summary>
    /// Matches summary, ID, temperature, or a date written in the given culture or as yyyy-MM-dd.
    /// The grid passes its current culture; the API receives the caller's culture explicitly.
    /// </summary>
    public static bool Matches(WeatherForecast row, string? search, CultureInfo? culture = null)
    {
        if (string.IsNullOrWhiteSpace(search)) return true;
        var filter = PrepareSearch(search, culture);
        return Matches(row, in filter);
    }

    internal static bool Matches(WeatherForecast row, in ForecastSearchFilter filter)
    {
        if (filter.IsEmpty) return true;
        var term = filter.Term.AsSpan();
        if (row.Summary is not null && row.Summary.AsSpan().Contains(term, StringComparison.OrdinalIgnoreCase)) return true;

        Span<char> buffer = stackalloc char[64];
        if (filter.CanMatchGuid && row.Id.TryFormat(buffer, out var written)
            && buffer[..written].Contains(term, StringComparison.OrdinalIgnoreCase))
            return true;

        if (row.Date is { } date)
        {
            if (filter.CanMatchShortDate && ContainsFormatted(date, "d", filter.Culture, term, buffer)) return true;
            if (filter.CanMatchIsoDate && ContainsFormatted(date, "yyyy-MM-dd", CultureInfo.InvariantCulture, term, buffer)) return true;
        }

        if (filter.CanMatchTemp)
        {
            if (row.TemperatureC is { } c && ContainsFormatted(c, default, filter.Culture, term, buffer)) return true;
            if (row.TemperatureF is { } f && ContainsFormatted(f, default, filter.Culture, term, buffer)) return true;
        }

        return false;
    }

    private static bool ContainsFormatted<T>(T value, ReadOnlySpan<char> format, IFormatProvider provider, ReadOnlySpan<char> term, Span<char> buffer)
        where T : ISpanFormattable, IFormattable
    {
        var formatted = value.TryFormat(buffer, out var written, format, provider)
            ? buffer[..written]
            : value.ToString(format.IsEmpty ? null : format.ToString(), provider).AsSpan();
        return formatted.Contains(term, StringComparison.OrdinalIgnoreCase);
    }
}
