using System.ComponentModel.DataAnnotations;

namespace WebClient.Shared.Features.Forecasts;

public sealed class WeatherForecast : IValidatableObject
{
    public WeatherForecast()
    {
        Id = Guid.NewGuid();
        Date = DateTime.Today;
        TemperatureC = 20;
        Summary = "Mild";
    }

    internal WeatherForecast(Guid id, DateTime? date, int? temperatureC, string summary)
    {
        Id = id;
        Date = date;
        TemperatureC = temperatureC;
        Summary = summary;
    }

    public Guid Id { get; set; }

    [Required]
    public DateTime? Date { get; set; }

    [Required, Range(-100, 100, ErrorMessage = "Use a temperature between -100 and 100 °C for this lab.")]
    public int? TemperatureC { get; set; }

    [Required, StringLength(120)]
    public string Summary { get; set; }

    public int? TemperatureF => TemperatureC is { } c ? (int)Math.Round(c * 9d / 5 + 32) : null;

    public WeatherForecast Copy() => new(Id, Date, TemperatureC, Summary);

    public void Apply(WeatherForecast draft)
    {
        Validator.ValidateObject(draft, new ValidationContext(draft), validateAllProperties: true);
        Date = draft.Date;
        TemperatureC = draft.TemperatureC;
        Summary = draft.Summary.Trim();
    }

    public IEnumerable<ValidationResult> Validate(ValidationContext validationContext)
    {
        if (Id == Guid.Empty)
            yield return new ValidationResult("A record needs an identity.", [nameof(Id)]);
        if (Date == DateTime.MinValue)
            yield return new ValidationResult("Choose a date.", [nameof(Date)]);
    }
}
